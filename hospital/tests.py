"""Specialty and schedule validation tests."""
from datetime import time

from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import DoctorProfile, User
from hospital.models import DoctorSchedule, Specialty


class SpecialtyTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(
            name_en="Neurology", name_ar="المخ والأعصاب", slug="neurology"
        )
        self.admin = User.objects.create_user(
            username="boss", password="Str0ngPass!2026", role=User.Role.ADMIN
        )

    @override_settings(LANGUAGE_CODE="en")
    def test_public_pages_render_from_the_database(self):
        self.assertEqual(self.client.get(reverse("hospital:specialty_list")).status_code, 200)
        response = self.client.get(reverse("hospital:specialty_detail", args=["neurology"]))
        self.assertContains(response, "Neurology")
        self.assertContains(response, "المخ والأعصاب")

    def test_specialty_page_follows_the_interface_language(self):
        """Arabic interface shows the Arabic specialty name, English the English one."""
        arabic = self.client.get(reverse("hospital:specialty_detail", args=["neurology"]))
        self.assertContains(arabic, "المخ والأعصاب")
        with override_settings(LANGUAGE_CODE="en"):
            english = self.client.get(reverse("hospital:specialty_detail", args=["neurology"]))
            self.assertContains(english, "Neurology")

    def test_admin_can_create_a_specialty(self):
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse("dashboards:staff_specialty_create"),
            {
                "name_en": "Dermatology", "name_ar": "الجلدية", "slug": "dermatology",
                "description_en": "Skin care", "description_ar": "", "icon": "fa-hand-dots",
                "is_active": "on",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Specialty.objects.filter(slug="dermatology").exists())

    def test_patient_cannot_create_a_specialty(self):
        patient = User.objects.create_user(
            username="pat", password="Str0ngPass!2026", role=User.Role.PATIENT
        )
        self.client.force_login(patient)
        response = self.client.get(reverse("dashboards:staff_specialty_create"))
        self.assertEqual(response.status_code, 403)


class ScheduleValidationTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(
            name_en="Cardiology", name_ar="القلب", slug="cardiology"
        )
        self.doctor_user = User.objects.create_user(
            username="doc", password="Str0ngPass!2026", role=User.Role.DOCTOR
        )
        self.doctor = DoctorProfile.objects.create(
            user=self.doctor_user, specialty=self.specialty, qualification="MD", clinic="A"
        )

    def test_end_time_must_be_after_start_time(self):
        schedule = DoctorSchedule(
            doctor=self.doctor, day_of_week=0, start_time=time(15, 0), end_time=time(9, 0)
        )
        with self.assertRaises(ValidationError):
            schedule.full_clean()

    def test_slot_duration_must_be_reasonable(self):
        schedule = DoctorSchedule(
            doctor=self.doctor, day_of_week=0, start_time=time(9, 0), end_time=time(12, 0),
            slot_duration=5,
        )
        with self.assertRaises(ValidationError):
            schedule.full_clean()
