"""All booking business rules live here, so that every entry point (web view,
test, management command) is validated in exactly the same way.

The rules implemented:
  * no appointment outside the doctor's active weekly schedule;
  * no appointment on a hospital holiday, during the doctor's time off, or
    while the doctor is marked unavailable;
  * no appointment in the past, and none in an already booked slot;
  * the schedule's ``max_appointments`` cap is respected;
  * a patient cannot hold two overlapping appointments;
  * a cancelled/rejected appointment releases its slot immediately;
  * two simultaneous requests for the same slot cannot both succeed
    (transaction + row lock + database unique constraint).
"""
from datetime import datetime, time, timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from accounts.models import DoctorProfile
from hospital.models import DoctorSchedule, DoctorTimeOff, Holiday

from .models import ACTIVE_STATUSES, Appointment


class BookingError(Exception):
    """A booking request broke one of the rules above."""


def _naive_now():
    return timezone.localtime().replace(tzinfo=None)


def _combine(day, value):
    return datetime.combine(day, value)


def day_blocked_reason(doctor, day):
    """Return a short reason when the doctor cannot work on that day."""
    if Holiday.objects.filter(date=day, is_active=True).exists():
        return "holiday"
    if not doctor.is_available:
        return "unavailable"
    if DoctorTimeOff.objects.filter(
        doctor=doctor, start_date__lte=day, end_date__gte=day
    ).exists():
        return "time_off"
    return None


def schedules_for(doctor, day):
    return DoctorSchedule.objects.filter(
        doctor=doctor, day_of_week=day.weekday(), is_active=True
    ).order_by("start_time")


def booked_ranges(doctor, day):
    return list(
        Appointment.objects.filter(doctor=doctor, date=day, status__in=ACTIVE_STATUSES)
        .values_list("start_time", "end_time")
    )


def get_available_slots(doctor, day):
    """Return a sorted list of (start_time, end_time) tuples that can be booked."""
    now = _naive_now()
    if day < now.date():
        return []
    if day_blocked_reason(doctor, day):
        return []

    booked = booked_ranges(doctor, day)
    slots = []

    for schedule in schedules_for(doctor, day):
        step = timedelta(minutes=schedule.slot_duration)
        cursor = _combine(day, schedule.start_time)
        window_end = _combine(day, schedule.end_time)

        used_in_window = sum(
            1 for start, _end in booked
            if schedule.start_time <= start < schedule.end_time
        )
        capacity = schedule.max_appointments - used_in_window
        if capacity <= 0:
            continue

        offered = 0
        while cursor + step <= window_end:
            slot_start = cursor.time()
            slot_end = (cursor + step).time()
            overlaps = any(start < slot_end and end > slot_start for start, end in booked)
            in_the_past = day == now.date() and cursor <= now
            if not overlaps and not in_the_past:
                slots.append((slot_start, slot_end))
                offered += 1
                if offered >= capacity:
                    break
            cursor += step

    # A doctor may have two windows on the same day: drop duplicates, keep order.
    return sorted(set(slots))


def upcoming_days(doctor, count=14, start=None):
    """[(date, number_of_free_slots)] for the next ``count`` days."""
    start = start or timezone.localdate()
    days = []
    for offset in range(count):
        day = start + timedelta(days=offset)
        days.append((day, len(get_available_slots(doctor, day))))
    return days


def next_day_with_slots(doctor, count=14):
    for day, free in upcoming_days(doctor, count):
        if free:
            return day
    return None


def _validate_slot(doctor, day, start_time):
    """Return the matching end time for a slot, or raise BookingError."""
    if isinstance(start_time, str):
        try:
            start_time = time.fromisoformat(start_time)
        except ValueError as exc:
            raise BookingError("Invalid time format.") from exc

    available = dict(get_available_slots(doctor, day))
    if start_time not in available:
        reason = day_blocked_reason(doctor, day)
        if reason == "holiday":
            raise BookingError("The hospital is closed on that date (public holiday).")
        if reason == "time_off":
            raise BookingError("The doctor is not available on that date.")
        if reason == "unavailable":
            raise BookingError("This doctor is currently not accepting appointments.")
        raise BookingError("That time slot is not available. Please pick another slot.")
    return available[start_time]


def book_appointment(patient, doctor, day, start_time, reason):
    """Create the appointment or raise BookingError with a human message."""
    if isinstance(start_time, str):
        try:
            start_time = time.fromisoformat(start_time)
        except ValueError as exc:
            raise BookingError("Invalid time format.") from exc

    if day < timezone.localdate():
        raise BookingError("You cannot book an appointment in the past.")
    if not reason or len(reason.strip()) < 10:
        raise BookingError("Please describe the reason for the visit (at least 10 characters).")

    with transaction.atomic():
        # Lock the doctor row so two patients cannot be validated at the same
        # moment. On SQLite the database itself serialises writers; on
        # PostgreSQL/MySQL this is a real row lock.
        DoctorProfile.objects.select_for_update().get(pk=doctor.pk)

        end_time = _validate_slot(doctor, day, start_time)

        clash = Appointment.objects.filter(
            patient=patient,
            date=day,
            status__in=ACTIVE_STATUSES,
            start_time__lt=end_time,
            end_time__gt=start_time,
        ).exists()
        if clash:
            raise BookingError("You already have another appointment that overlaps this time.")

        try:
            with transaction.atomic():
                appointment = Appointment.objects.create(
                    patient=patient,
                    doctor=doctor,
                    date=day,
                    start_time=start_time,
                    end_time=end_time,
                    reason=reason.strip(),
                    status=Appointment.Status.PENDING,
                )
        except IntegrityError as exc:
            raise BookingError(
                "Someone booked this slot a moment before you. Please choose another time."
            ) from exc

    return appointment


def cancel_appointment(appointment, by_user):
    """Cancel an appointment if ``by_user`` is allowed to."""
    if appointment.status in (Appointment.Status.CANCELLED, Appointment.Status.COMPLETED):
        raise BookingError("This appointment can no longer be cancelled.")
    if by_user.is_patient and appointment.patient_id != by_user.pk:
        raise BookingError("You can only cancel your own appointments.")
    if by_user.is_doctor and appointment.doctor.user_id != by_user.pk:
        raise BookingError("You can only cancel appointments assigned to you.")
    with transaction.atomic():
        appointment.status = Appointment.Status.CANCELLED
        appointment.save(update_fields=["status", "updated_at"])
    return appointment


def set_status(appointment, new_status, by_user):
    """Doctor / administrator status change with ownership checks."""
    allowed = {
        Appointment.Status.APPROVED,
        Appointment.Status.REJECTED,
        Appointment.Status.COMPLETED,
        Appointment.Status.CANCELLED,
    }
    if new_status not in allowed:
        raise BookingError("Unknown status.")
    if by_user.is_doctor and appointment.doctor.user_id != by_user.pk:
        raise BookingError("You can only manage appointments assigned to you.")
    if by_user.is_patient:
        raise BookingError("Patients cannot change the status of an appointment.")
    with transaction.atomic():
        appointment.status = new_status
        appointment.save(update_fields=["status", "updated_at"])
    return appointment
