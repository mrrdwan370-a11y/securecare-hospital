"""Render the app pages to HTML files that headless Chrome can screenshot.

Pages that need a login are rendered through the Django test client (so the
real session and the real templates are used), then written to /tmp/preview
with a <base> tag pointing at the running development server, which is what
serves the CSS, fonts and JavaScript.
"""
import os
import pathlib
import sys

sys.path.insert(0, "/workspace/securecare")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "securecare.settings")
os.environ.setdefault("ALLOWED_HOSTS", "127.0.0.1,localhost,testserver")
os.environ["LAB_MODE"] = "True"

import django  # noqa: E402

django.setup()

from django.test import Client  # noqa: E402

from accounts.models import DoctorProfile, User  # noqa: E402
from appointments.models import Appointment  # noqa: E402

OUT = pathlib.Path("/tmp/preview")
OUT.mkdir(exist_ok=True)
BASE = '<base href="http://127.0.0.1:8000/">'

doctor = DoctorProfile.objects.first()
patient = User.objects.get(username="omar.patient")
appointment = Appointment.objects.filter(patient=patient).first()

PAGES = [
    ("home", "/", None),
    ("doctors", "/hospital/doctors/", None),
    ("booking", f"/appointments/book/{doctor.pk}/", "omar.patient"),
    ("patient_dashboard", "/dashboard/patient/", "omar.patient"),
    ("doctor_dashboard", "/dashboard/doctor/", "dr.hassan"),
    ("admin_dashboard", "/dashboard/staff/", "admin"),
]
PASSWORDS = {"omar.patient": "Patient@2026", "dr.hassan": "Doctor@2026", "admin": "Admin@SecureCare2026"}


def render(name, url, username, lang, theme):
    client = Client()
    client.cookies["django_language"] = lang
    client.cookies["theme"] = theme
    if username:
        assert client.login(username=username, password=PASSWORDS[username]), username
    response = client.get(url)
    html = response.content.decode("utf-8")
    # Make the page openable straight from disk: relative asset paths, no <base>,
    # so headless Chrome loads the CSS and the icon fonts without a server.
    html = html.replace('"/static/', '"static/').replace("'/static/", "'static/")
    html = html.replace("url(/static/", "url(static/")
    path = OUT / f"{name}__{lang}__{theme}.html"
    path.write_text(html, encoding="utf-8")
    return response.status_code, path


if __name__ == "__main__":
    ok = 0
    for name, url, username in PAGES:
        for lang in ("ar", "en"):
            for theme in ("light", "dark"):
                status, path = render(name, url, username, lang, theme)
                ok += status == 200
                print(f"{status} {path.name}")
    print("rendered ok:", ok, "of", len(PAGES) * 4)
