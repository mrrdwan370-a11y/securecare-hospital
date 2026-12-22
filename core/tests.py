"""Tests for the bilingual interface and the light/dark theme."""
import pathlib

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class LanguageSwitchTests(TestCase):
    def test_default_language_is_arabic_and_rtl(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'lang="ar"')
        self.assertContains(response, 'dir="rtl"')
        self.assertContains(response, "الرئيسية")          # Home in Arabic
        self.assertContains(response, "الوضع الليلي")      # Dark mode label

    def test_switch_to_english_gives_ltr_english_page(self):
        response = self.client.post(
            reverse("set_language"), {"language": "en", "next": reverse("core:home")}, follow=True
        )
        self.assertContains(response, 'lang="en"')
        self.assertContains(response, 'dir="ltr"')
        self.assertContains(response, ">Home<")
        self.assertNotContains(response, "الرئيسية")

    def test_switch_back_to_arabic(self):
        self.client.post(reverse("set_language"), {"language": "en", "next": "/"})
        response = self.client.post(
            reverse("set_language"), {"language": "ar", "next": reverse("core:home")}, follow=True
        )
        self.assertContains(response, 'dir="rtl"')
        self.assertContains(response, "الرئيسية")

    def test_language_switch_is_on_the_dashboard_and_login_page(self):
        user = User.objects.create_user(
            username="pat", password="Str0ngPass!2026", role=User.Role.PATIENT
        )
        self.client.force_login(user)
        dashboard = self.client.get(reverse("dashboards:patient"))
        self.assertContains(dashboard, reverse("set_language"))
        self.assertContains(dashboard, 'value="ar"')
        self.assertContains(dashboard, 'value="en"')
        self.client.logout()
        login = self.client.get(reverse("accounts:login"))
        self.assertContains(login, reverse("set_language"))

    def test_english_interface_still_shows_model_data(self):
        """Switching the interface must not touch the data itself."""
        from hospital.models import Specialty

        Specialty.objects.create(name_en="Cardiology", name_ar="القلب", slug="cardiology")
        response = self.client.post(
            reverse("set_language"), {"language": "en", "next": reverse("hospital:specialty_list")}, follow=True
        )
        self.assertContains(response, "Cardiology")
        self.assertContains(response, "القلب")


class ThemeTests(TestCase):
    def test_default_theme_is_light(self):
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'data-bs-theme="light"')
        self.assertContains(response, "fa-moon")

    def test_theme_cookie_is_respected_by_the_server(self):
        self.client.cookies["theme"] = "dark"
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'data-bs-theme="dark"')
        self.assertContains(response, "fa-sun")
        self.assertContains(response, 'aria-pressed="true"')

    def test_theme_survives_a_page_change(self):
        self.client.cookies["theme"] = "dark"
        self.client.get(reverse("core:home"))
        response = self.client.get(reverse("hospital:doctor_list"))
        self.assertContains(response, 'data-bs-theme="dark"')

    def test_toggle_is_present_on_every_page(self):
        for name in ("core:home", "core:contact", "hospital:specialty_list", "accounts:login"):
            response = self.client.get(reverse(name))
            self.assertContains(response, "data-theme-toggle")

    def test_theme_script_stores_the_choice(self):
        script = (pathlib.Path(__file__).resolve().parent.parent
                  / "static" / "js" / "theme.js").read_text(encoding="utf-8")
        self.assertIn("localStorage", script)
        self.assertIn("theme=", script)
        self.assertIn("data-bs-theme", script)
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, "js/theme.js")

    def test_invalid_cookie_falls_back_to_light(self):
        self.client.cookies["theme"] = "neon"
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, 'data-bs-theme="light"')
