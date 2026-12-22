"""The isolated lab must never be reachable in a normal run."""
from django.test import RequestFactory, TestCase, override_settings

from securitylab import views
from securitylab.models import LabUser


class LabIsolationTests(TestCase):
    def setUp(self):
        LabUser.objects.create(username="ahmed.ali", full_name="Ahmed Ali", role="patient", fake_secret="X")
        self.factory = RequestFactory()

    @override_settings(LAB_MODE=False)
    def test_lab_is_refused_when_switched_off(self):
        request = self.factory.get("/lab/vulnerable/", {"username": "x"})
        request.META["REMOTE_ADDR"] = "127.0.0.1"
        with self.assertRaises(Exception):
            views.lab_search_vulnerable(request)

    @override_settings(LAB_MODE=True)
    def test_lab_refuses_a_non_local_client(self):
        request = self.factory.get("/lab/vulnerable/", {"username": "x"})
        request.META["REMOTE_ADDR"] = "203.0.113.9"
        with self.assertRaises(Exception):
            views.lab_search_vulnerable(request)

    @override_settings(LAB_MODE=True)
    def test_safe_endpoint_ignores_injection_payloads(self):
        request = self.factory.get("/lab/safe/", {"username": "' OR '1'='1"})
        request.META["REMOTE_ADDR"] = "127.0.0.1"
        response = views.lab_search_safe(request)
        self.assertNotIn(b"Ahmed Ali", response.content)

    @override_settings(LAB_MODE=True)
    def test_lab_url_is_not_registered_when_off(self):
        # The URL prefix is added in securecare/urls.py only when LAB_MODE is on,
        # so in this test run (LAB_MODE defaults to False) /lab/ must 404.
        self.assertEqual(self.client.get("/lab/").status_code, 404)
