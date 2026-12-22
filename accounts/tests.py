"""Authentication, registration and authorisation tests."""
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import DoctorProfile, PatientProfile, User
from hospital.models import Specialty


class RegistrationTests(TestCase):
    def test_patient_can_register_and_profile_is_created(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newpatient",
                "first_name": "New",
                "last_name": "Patient",
                "email": "new@example.com",
                "phone": "01000000000",
                "password1": "Str0ngPass!2026",
                "password2": "Str0ngPass!2026",
            },
        )
        self.assertRedirects(response, reverse("accounts:login"))
        user = User.objects.get(username="newpatient")
        self.assertEqual(user.role, User.Role.PATIENT)
        self.assertTrue(PatientProfile.objects.filter(user=user).exists())
        self.assertFalse(user.is_staff)

    def test_registration_cannot_choose_admin_role(self):
        """A role field posted by the browser is ignored: the form always
        creates a patient."""
        self.client.post(
            reverse("accounts:register"),
            {
                "username": "sneaky",
                "first_name": "Sneaky",
                "last_name": "User",
                "email": "sneaky@example.com",
                "password1": "Str0ngPass!2026",
                "password2": "Str0ngPass!2026",
                "role": "admin",
                "is_staff": "on",
                "is_superuser": "on",
            },
        )
        user = User.objects.get(username="sneaky")
        self.assertEqual(user.role, User.Role.PATIENT)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_weak_password_is_rejected(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "weakuser",
                "first_name": "Weak",
                "last_name": "User",
                "email": "weak@example.com",
                "password1": "12345678",
                "password2": "12345678",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="weakuser").exists())

    def test_duplicate_email_is_rejected(self):
        User.objects.create_user(username="first", email="dup@example.com", password="Str0ngPass!2026")
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "second",
                "first_name": "Second",
                "last_name": "User",
                "email": "dup@example.com",
                "password1": "Str0ngPass!2026",
                "password2": "Str0ngPass!2026",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="second").exists())


class LoginTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            username="patient1", password="Str0ngPass!2026", role=User.Role.PATIENT
        )

    def tearDown(self):
        cache.clear()

    def test_login_success_redirects_to_dashboard(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "patient1", "password": "Str0ngPass!2026"}
        )
        self.assertRedirects(response, reverse("dashboards:home"), fetch_redirect_response=False)

    def test_login_failure_shows_error(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "patient1", "password": "wrong-password"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "اسم المستخدم أو كلمة السر غلط")

    @override_settings(LOGIN_MAX_ATTEMPTS=5, LOGIN_LOCKOUT_MINUTES=15)
    def test_account_locks_after_five_failures(self):
        for _ in range(5):
            self.client.post(reverse("accounts:login"), {"username": "patient1", "password": "bad"})
        # Even the correct password is refused while the lock is active.
        response = self.client.post(
            reverse("accounts:login"), {"username": "patient1", "password": "Str0ngPass!2026"},
            follow=True,
        )
        self.assertContains(response, "locked")
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.assertEqual(self.client.post(reverse("accounts:logout")).status_code, 302)

    def test_inactive_user_cannot_log_in(self):
        self.user.is_active = False
        self.user.save()
        response = self.client.post(
            reverse("accounts:login"), {"username": "patient1", "password": "Str0ngPass!2026"}
        )
        self.assertEqual(response.status_code, 200)


class RoleAccessTests(TestCase):
    def setUp(self):
        self.specialty = Specialty.objects.create(
            name_en="Cardiology", name_ar="القلب", slug="cardiology"
        )
        self.patient = User.objects.create_user(
            username="pat", password="Str0ngPass!2026", role=User.Role.PATIENT
        )
        self.doctor_user = User.objects.create_user(
            username="doc", password="Str0ngPass!2026", role=User.Role.DOCTOR
        )
        DoctorProfile.objects.create(
            user=self.doctor_user, specialty=self.specialty, qualification="MD",
            clinic="Clinic A", consultation_fee=100,
        )
        self.admin = User.objects.create_user(
            username="boss", password="Str0ngPass!2026", role=User.Role.ADMIN
        )

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse("dashboards:patient"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response["Location"])

    def test_patient_cannot_open_doctor_dashboard(self):
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(reverse("dashboards:doctor")).status_code, 403)

    def test_patient_cannot_open_admin_area(self):
        self.client.force_login(self.patient)
        self.assertEqual(self.client.get(reverse("dashboards:staff")).status_code, 403)

    def test_doctor_cannot_open_admin_area(self):
        self.client.force_login(self.doctor_user)
        self.assertEqual(self.client.get(reverse("dashboards:staff")).status_code, 403)

    def test_doctor_cannot_open_patient_dashboard(self):
        self.client.force_login(self.doctor_user)
        self.assertEqual(self.client.get(reverse("dashboards:patient")).status_code, 403)

    def test_administrator_opens_admin_area(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse("dashboards:staff")).status_code, 200)

    def test_doctor_cannot_promote_self_to_admin(self):
        """There is no endpoint that lets a doctor change their own role."""
        self.client.force_login(self.doctor_user)
        self.client.post(
            reverse("dashboards:staff_doctor_update", args=[self.doctor_user.doctor_profile.pk]),
            {"role": "admin", "is_staff": "on"},
        )
        self.doctor_user.refresh_from_db()
        self.assertEqual(self.doctor_user.role, User.Role.DOCTOR)
        self.assertFalse(self.doctor_user.is_staff)

    def test_role_property_of_admin_keeps_staff_flag(self):
        self.assertTrue(self.admin.is_staff)
        self.patient.save()
        self.patient.refresh_from_db()
        self.assertFalse(self.patient.is_staff)
