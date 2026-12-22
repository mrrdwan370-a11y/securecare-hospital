"""Patient-side booking flow and appointment views."""
from datetime import datetime

from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from accounts.decorators import patient_required
from accounts.models import DoctorProfile
from auditlog.models import AuditLog
from auditlog.utils import log_action

from .forms import BookingForm
from .models import Appointment
from .services import (
    BookingError,
    book_appointment,
    cancel_appointment,
    day_blocked_reason,
    get_available_slots,
    next_day_with_slots,
    upcoming_days,
)


def _parse_day(raw):
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


@patient_required
@require_http_methods(["GET", "POST"])
def book(request, doctor_id):
    doctor = get_object_or_404(
        DoctorProfile.objects.select_related("user", "specialty"), pk=doctor_id, is_available=True
    )

    day = _parse_day(request.POST.get("date") or request.GET.get("date"))
    if day is None:
        day = next_day_with_slots(doctor) or timezone.localdate()

    days = upcoming_days(doctor, 14)
    slots = get_available_slots(doctor, day)
    blocked = day_blocked_reason(doctor, day)

    form = BookingForm(request.POST or None, doctor=doctor, day=day)

    if request.method == "POST":
        posted_time = request.POST.get("start_time", "")
        if blocked:
            messages.error(request, _("The doctor is not available on that date."))
        elif not slots:
            messages.error(request, _("There are no free slots on that date. Please choose another day."))
        elif posted_time not in {start.strftime("%H:%M") for start, _end in slots}:
            messages.error(request, _("That time slot is not available any more. Please pick another slot."))
        elif form.is_valid():
            try:
                appointment = book_appointment(
                    patient=request.user,
                    doctor=doctor,
                    day=form.cleaned_data["date"],
                    start_time=form.cleaned_data["start_time"],
                    reason=form.cleaned_data["reason"],
                )
            except BookingError as exc:
                messages.error(request, str(exc))
            else:
                log_action(
                    request,
                    "appointment_booked",
                    f"Patient {request.user.username} booked {doctor.full_name} on {appointment.date} {appointment.start_time:%H:%M}",
                    obj=appointment,
                )
                messages.success(request, _("Your appointment request was sent to the doctor."))
                return redirect("appointments:detail", pk=appointment.pk)

    return render(
        request,
        "appointments/book.html",
        {
            "doctor": doctor,
            "form": form,
            "day": day,
            "days": days,
            "slots": slots,
            "blocked": blocked,
        },
    )


@require_http_methods(["GET"])
def appointment_detail(request, pk):
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    appointment = get_object_or_404(
        Appointment.objects.select_related("doctor__user", "doctor__specialty", "patient"), pk=pk
    )
    user = request.user
    allowed = (
        user.is_administrator
        or (user.is_patient and appointment.patient_id == user.pk)
        or (user.is_doctor and appointment.doctor.user_id == user.pk)
    )
    if not allowed:
        log_action(request, "idor_attempt_blocked",
                   f"User {user.username} tried to open appointment #{pk} of another user",
                   severity=AuditLog.Severity.WARNING)
        raise PermissionDenied("You are not allowed to open this appointment.")
    return render(request, "appointments/detail.html", {"appointment": appointment})


@patient_required
@require_POST
def cancel(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if appointment.patient_id != request.user.pk:
        # a patient may only cancel their own appointment; record the attempt
        log_action(request, "idor_attempt_blocked",
                   f"User {request.user.username} tried to cancel appointment #{pk} of another user",
                   severity=AuditLog.Severity.WARNING)
    try:
        cancel_appointment(appointment, request.user)
    except BookingError as exc:
        messages.error(request, str(exc))
        return redirect("appointments:detail", pk=pk)
    log_action(request, "appointment_cancelled",
               f"Patient {request.user.username} cancelled appointment #{pk}", obj=appointment)
    messages.success(request, _("Your appointment was cancelled and the slot is free again."))
    return redirect("dashboards:patient")


@patient_required
def my_appointments(request):
    status = request.GET.get("status", "")
    appointments = Appointment.objects.filter(patient=request.user).select_related(
        "doctor__user", "doctor__specialty"
    )
    if status in dict(Appointment.Status.choices):
        appointments = appointments.filter(status=status)
    upcoming = [a for a in appointments if a.is_active and a.date >= timezone.localdate()]
    past = [a for a in appointments if a not in upcoming]
    return render(
        request,
        "appointments/my_appointments.html",
        {"appointments": appointments, "upcoming": upcoming, "past": past, "status": status},
    )
