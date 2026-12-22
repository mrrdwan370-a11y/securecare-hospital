"""Booking rules, double-booking prevention, IDOR and CSRF tests."""
from datetime import time, timedelta

from django.db import IntegrityError, transaction
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import DoctorProfile, PatientProfile, User
from appointments.models import Appointment
from appointments.services import (
    BookingError,
    book_appointment,
    cancel_appointment,
    get_available_slots,
)
from hospital.models import DoctorSchedule, DoctorTimeOff, Holiday, Specialty


def next_weekday(weekday, min_offset=1):
    """The next date (at least ``min_offset`` days away) with this weekday."""
    day = timezone.localdate() + timedelta(days=min_offset)
    while day.weekday() != weekday:
        day += timedelta(days=1)
    return day


class BookingBase(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(
            name_en="Cardiology", name_ar="القلب", slug="cardiology"
        )
        self.doctor_user = User.objects.create_user(
            username="doc1", password="Str0ngPass!2026",
            first_name="Hassan", last_name="Mahmoud", role=User.Role.DOCTOR,
        )
        self.doctor = DoctorProfile.objects.create(
            user=self.doctor_user, specialty=self.specialty, qualification="MD",
            clinic="Clinic A", consultation_fee=200, years_experience=10,
        )
        # Monday 09:00-12:00, 30 minute slots, max 6 appointments
        self.schedule = DoctorSchedule.objects.create(
            doctor=self.doctor, day_of_week=0, start_time=time(9, 0), end_time=time(12, 0),
            slot_duration=30, max_appointments=6, is_active=True,
        )
        self.patient = User.objects.create_user(
            username="pat1", password="Str0ngPass!2026",
            first_name="Omar", last_name="Radwan", role=User.Role.PATIENT,
        )
        PatientProfile.objects.create(user=self.patient)
        self.other_patient = User.objects.create_user(
            username="pat2", password="Str0ngPass!2026", role=User.Role.PATIENT
        )
        PatientProfile.objects.create(user=self.other_patient)
        self.admin = User.objects.create_user(
            username="boss", password="Str0ngPass!2026", role=User.Role.ADMIN
        )
        self.day = next_weekday(0)  # next Monday


class SlotGenerationTests(BookingBase):
    def test_slots_follow_the_schedule(self):
        slots = get_available_slots(self.doctor, self.day)
        self.assertEqual(len(slots), 6)
        self.assertEqual(slots[0][0], time(9, 0))
        self.assertEqual(slots[-1][1], time(12, 0))

    def test_no_slots_on_a_day_without_a_schedule(self):
        other_day = next_weekday(2)  # Wednesday, no schedule
        self.assertEqual(get_available_slots(self.doctor, other_day), [])

    def test_no_slots_in_the_past(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        self.assertEqual(get_available_slots(self.doctor, yesterday), [])

    def test_holiday_blocks_all_slots(self):
        Holiday.objects.create(date=self.day, name_en="Hospital day")
        self.assertEqual(get_available_slots(self.doctor, self.day), [])

    def test_time_off_blocks_all_slots(self):
        DoctorTimeOff.objects.create(doctor=self.doctor, start_date=self.day, end_date=self.day)
        self.assertEqual(get_available_slots(self.doctor, self.day), [])

    def test_unavailable_doctor_has_no_slots(self):
        self.doctor.is_available = False
        self.doctor.save()
        self.assertEqual(get_available_slots(self.doctor, self.day), [])

    def test_max_appointments_caps_the_slots(self):
        self.schedule.max_appointments = 2
        self.schedule.save()
        self.assertEqual(len(get_available_slots(self.doctor, self.day)), 2)


class BookingRuleTests(BookingBase):
    def test_booking_inside_the_schedule_succeeds(self):
        appointment = book_appointment(self.patient, self.doctor, self.day, time(9, 0), "Chest pain follow-up")
        self.assertEqual(appointment.status, Appointment.Status.PENDING)
        self.assertEqual(appointment.end_time, time(9, 30))
        self.assertEqual(Appointment.objects.count(), 1)

    def test_booking_outside_working_hours_is_refused(self):
        with self.assertRaises(BookingError):
            book_appointment(self.patient, self.doctor, self.day, time(20, 0), "Late night visit")

    def test_booking_in_the_past_is_refused(self):
        with self.assertRaises(BookingError):
            book_appointment(self.patient, self.doctor, self.day - timedelta(days=30), time(9, 0), "Past visit")

    def test_booking_on_a_holiday_is_refused(self):
        Holiday.objects.create(date=self.day, name_en="Holiday")
        with self.assertRaises(BookingError):
            book_appointment(self.patient, self.doctor, self.day, time(9, 0), "Holiday visit")

    def test_short_reason_is_refused(self):
        with self.assertRaises(BookingError):
            book_appointment(self.patient, self.doctor, self.day, time(9, 0), "pain")

    def test_same_slot_cannot_be_booked_twice(self):
        book_appointment(self.patient, self.doctor, self.day, time(9, 0), "First booking here")
        with self.assertRaises(BookingError):
            book_appointment(self.other_patient, self.doctor, self.day, time(9, 0), "Second booking here")
        self.assertEqual(Appointment.objects.count(), 1)

    def test_patient_cannot_hold_overlapping_appointments(self):
        other_doctor_user = User.objects.create_user(
            username="doc2", password="Str0ngPass!2026", role=User.Role.DOCTOR
        )
        other_doctor = DoctorProfile.objects.create(
            user=other_doctor_user, specialty=self.specialty, qualification="MD",
            clinic="Clinic B", consultation_fee=150,
        )
        DoctorSchedule.objects.create(
            doctor=other_doctor, day_of_week=0, start_time=time(9, 0), end_time=time(12, 0),
            slot_duration=30, max_appointments=6, is_active=True,
        )
        book_appointment(self.patient, self.doctor, self.day, time(9, 0), "First visit reason")
        with self.assertRaises(BookingError):
            book_appointment(self.patient, other_doctor, self.day, time(9, 0), "Overlapping visit")
        self.assertEqual(Appointment.objects.filter(patient=self.patient).count(), 1)

    def test_cancelled_appointment_releases_the_slot(self):
        appointment = book_appointment(self.patient, self.doctor, self.day, time(9, 0), "First booking here")
        cancel_appointment(appointment, self.patient)
        self.assertIn(time(9, 0), [start for start, _end in get_available_slots(self.doctor, self.day)])
        # somebody else can now take the slot
        book_appointment(self.other_patient, self.doctor, self.day, time(9, 0), "Taking the freed slot")

    def test_database_constraint_blocks_a_duplicate_active_slot(self):
        """Even if the service layer were bypassed, the database refuses the row."""
        book_appointment(self.patient, self.doctor, self.day, time(9, 0), "First booking here")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Appointment.objects.create(
                    patient=self.other_patient, doctor=self.doctor, date=self.day,
                    start_time=time(9, 0), end_time=time(9, 30),
                    reason="Direct insert bypassing the service", status=Appointment.Status.PENDING,
                )


class BookingViewTests(BookingBase):
    def setUp(self):
        super().setUp()
        self.client.force_login(self.patient)

    def test_booking_page_shows_free_slots(self):
        response = self.client.get(reverse("appointments:book", args=[self.doctor.pk]),
                                   {"date": self.day.isoformat()})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "09:00 AM")

    @override_settings(LANGUAGE_CODE="en")
    def test_booking_post_creates_the_appointment(self):
        response = self.client.post(
            reverse("appointments:book", args=[self.doctor.pk]),
            {"date": self.day.isoformat(), "start_time": "09:00", "reason": "Routine check-up visit"},
            follow=True,
        )
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertContains(response, "appointment request was sent")

    @override_settings(LANGUAGE_CODE="en")
    def test_booking_post_with_a_taken_slot_is_rejected(self):
        book_appointment(self.other_patient, self.doctor, self.day, time(9, 0), "Someone else booked it")
        response = self.client.post(
            reverse("appointments:book", args=[self.doctor.pk]),
            {"date": self.day.isoformat(), "start_time": "09:00", "reason": "Trying a taken slot"},
            follow=True,
        )
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertContains(response, "not available")

    def test_doctor_cannot_book_an_appointment(self):
        self.client.force_login(self.doctor_user)
        response = self.client.get(reverse("appointments:book", args=[self.doctor.pk]))
        self.assertEqual(response.status_code, 403)

    def test_anonymous_visitor_is_asked_to_log_in(self):
        self.client.logout()
        response = self.client.get(reverse("appointments:book", args=[self.doctor.pk]))
        self.assertEqual(response.status_code, 302)


class ObjectLevelSecurityTests(BookingBase):
    def setUp(self):
        super().setUp()
        self.appointment = book_appointment(
            self.patient, self.doctor, self.day, time(9, 0), "Private patient information"
        )

    def test_another_patient_cannot_open_the_appointment(self):
        self.client.force_login(self.other_patient)
        response = self.client.get(reverse("appointments:detail", args=[self.appointment.pk]))
        self.assertEqual(response.status_code, 403)

    def test_another_patient_cannot_cancel_the_appointment(self):
        self.client.force_login(self.other_patient)
        self.client.post(reverse("appointments:cancel", args=[self.appointment.pk]))
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.PENDING)

    def test_owner_can_cancel(self):
        self.client.force_login(self.patient)
        self.client.post(reverse("appointments:cancel", args=[self.appointment.pk]))
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.CANCELLED)

    def test_doctor_can_open_his_own_appointment(self):
        self.client.force_login(self.doctor_user)
        self.assertEqual(
            self.client.get(reverse("appointments:detail", args=[self.appointment.pk])).status_code, 200
        )

    def test_another_doctor_cannot_approve_the_appointment(self):
        other_user = User.objects.create_user(
            username="doc3", password="Str0ngPass!2026", role=User.Role.DOCTOR
        )
        DoctorProfile.objects.create(
            user=other_user, specialty=self.specialty, qualification="MD", clinic="Clinic C"
        )
        self.client.force_login(other_user)
        self.client.post(
            reverse("dashboards:doctor_appointment_action", args=[self.appointment.pk, "approve"])
        )
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.PENDING)

    def test_doctor_approves_his_own_appointment(self):
        self.client.force_login(self.doctor_user)
        self.client.post(
            reverse("dashboards:doctor_appointment_action", args=[self.appointment.pk, "approve"])
        )
        self.appointment.refresh_from_db()
        self.assertEqual(self.appointment.status, Appointment.Status.APPROVED)

    def test_doctor_list_shows_only_his_appointments(self):
        other_user = User.objects.create_user(
            username="doc4", password="Str0ngPass!2026", role=User.Role.DOCTOR
        )
        DoctorProfile.objects.create(
            user=other_user, specialty=self.specialty, qualification="MD", clinic="Clinic D"
        )
        self.client.force_login(other_user)
        response = self.client.get(reverse("dashboards:doctor_appointments"))
        self.assertNotContains(response, "Private patient information")


class CsrfTests(BookingBase):
    def test_post_without_csrf_token_is_refused(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.patient)
        response = client.post(
            reverse("appointments:book", args=[self.doctor.pk]),
            {"date": self.day.isoformat(), "start_time": "09:00", "reason": "No csrf token here"},
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Appointment.objects.count(), 0)


class InputValidationTests(BookingBase):
    def test_sql_injection_payload_is_harmless_in_search(self):
        """The ORM parameterises the query, so the payload is just text."""
        response = self.client.get(reverse("hospital:doctor_list"), {"q": "' OR 1=1 --"})
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Hassan Mahmoud")

    def test_sql_injection_payload_cannot_break_login(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "admin' OR '1'='1", "password": "x"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_xss_payload_is_escaped_in_the_page(self):
        self.client.force_login(self.patient)
        self.client.post(
            reverse("appointments:book", args=[self.doctor.pk]),
            {
                "date": self.day.isoformat(),
                "start_time": "09:00",
                "reason": "<script>alert('xss')</script> long enough reason",
            },
        )
        appointment = Appointment.objects.first()
        response = self.client.get(reverse("appointments:detail", args=[appointment.pk]))
        self.assertNotContains(response, "<script>alert('xss')</script>")
        self.assertContains(response, "&lt;script&gt;")
