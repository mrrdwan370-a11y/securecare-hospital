"""Authorized manual security tests against the local SecureCare instance.
Every result below is produced by a real HTTP request; nothing is hardcoded.
"""
import json, re, urllib.request, urllib.parse, http.cookiejar, ssl, sys

BASE = "http://127.0.0.1:8000"
results = []

def client():
    cj = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj)), cj

def get(opener, path, redirect=True):
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    req = urllib.request.Request(BASE + path, method="GET")
    try:
        r = opener.open(req)
        return r.getcode(), r.read().decode("utf-8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)

def post(opener, path, data, referer=None):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(BASE + path, data=body, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    if referer: req.add_header("Referer", BASE + referer)
    try:
        r = opener.open(req)
        return r.getcode(), r.read().decode("utf-8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)

def token(html):
    m = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html)
    return m.group(1) if m else None

def record(test_id, title, expected, observed, ok):
    results.append({"id": test_id, "title": title, "expected": expected, "observed": observed, "result": "PASS" if ok else "FAIL"})
    print(f"[{'PASS' if ok else 'FAIL'}] {test_id} {title} -> {observed}")

# ---- T1 anonymous access to a protected dashboard
o, _ = client()
code, body, hdr = get(o, "/dashboard/patient/")
bounced = code == 200 and "Sign in to SecureCare" in body
record("T1", "Anonymous user opens /dashboard/patient/", "bounced to the login page",
       f"final HTTP {code}; login form shown: {bounced}", bounced)

# ---- T2 login as patient and read the session cookie flags
o, cj = client()
code, body, _ = get(o, "/accounts/login/")
post(o, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "omar.patient", "password": "Patient@2026"}, "/accounts/login/")
session_cookie = [c for c in cj if c.name == "sessionid"]
flags = f"HttpOnly={session_cookie[0].has_nonstandard_attr('HttpOnly')} Secure={session_cookie[0].secure} SameSite={session_cookie[0].get_nonstandard_attr('SameSite')}" if session_cookie else "no session cookie"
code2, body2, _ = get(o, "/dashboard/patient/")
record("T2", "Session cookie flags after a real login", "HttpOnly, SameSite=Lax",
       f"{flags}; dashboard HTTP {code2}", bool(session_cookie) and session_cookie[0].has_nonstandard_attr("HttpOnly") and code2 == 200)

# ---- T3 IDOR: patient B opens patient A's appointment
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "securecare.settings")
sys.path.insert(0, "/workspace/securecare")
import django; django.setup()
from appointments.models import Appointment
appt = Appointment.objects.filter(patient__username="omar.patient").first()
o2, _ = client()
code, body, _ = get(o2, "/accounts/login/")
post(o2, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "salma.patient", "password": "Patient@2026"}, "/accounts/login/")
code, body, _ = get(o2, f"/appointments/{appt.pk}/")
record("T3", f"IDOR: salma.patient opens appointment #{appt.pk} owned by omar.patient", "403 Forbidden",
       f"HTTP {code}", code == 403)

# ---- T4 doctor opens the administrator area
o3, _ = client()
code, body, _ = get(o3, "/accounts/login/")
post(o3, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "dr.hassan", "password": "Doctor@2026"}, "/accounts/login/")
code, _, _ = get(o3, "/dashboard/staff/")
record("T4", "Doctor opens the administrator dashboard", "403 Forbidden", f"HTTP {code}", code == 403)

# ---- T5 CSRF: POST a booking with no token
o4, _ = client()
code, body, _ = get(o4, "/accounts/login/")
post(o4, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "youssef.patient", "password": "Patient@2026"}, "/accounts/login/")
from accounts.models import DoctorProfile
doc = DoctorProfile.objects.first()
code, _, _ = post(o4, f"/appointments/book/{doc.pk}/", {"date": "2027-01-04", "start_time": "09:00", "reason": "csrf test without token"})
record("T5", "Booking POST without a CSRF token", "403 Forbidden", f"HTTP {code}", code == 403)

# ---- T6 SQL injection in the login form
o5, _ = client()
code, body, _ = get(o5, "/accounts/login/")
code, body, _ = post(o5, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "admin' OR '1'='1' --", "password": "anything"}, "/accounts/login/")
logged_in = "/accounts/login/" not in body and "Wrong username" not in body
record("T6", "SQL injection payload in the login form", "login refused",
       f"HTTP {code}; still on the login page with an error: {'Wrong username' in body}", code == 200 and "Wrong username" in body)

# ---- T7 XSS payload stored as the reason of an appointment
o6, _ = client()
code, body, _ = get(o6, "/accounts/login/")
post(o6, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "salma.patient", "password": "Patient@2026"}, "/accounts/login/")
code, page, _ = get(o6, f"/appointments/book/{doc.pk}/")
# find a free slot from the rendered page
slots = re.findall(r'name="start_time" value="([0-9:]+)"', page)
day = re.search(r'name="date" value="([0-9-]+)"', page).group(1)
xss = "<script>alert('xss')</script>"
if slots:
    code, body, _ = post(o6, f"/appointments/book/{doc.pk}/", {"csrfmiddlewaretoken": token(page), "date": day, "start_time": slots[0], "reason": xss + " stored in the reason field"})
    stored = Appointment.objects.filter(reason__contains="<script>").order_by("-pk").first()
    code2, page2, _ = get(o6, f"/appointments/{stored.pk}/") if stored else (0, "", {})
    record("T7", "Stored XSS payload in the appointment reason", "payload escaped, never executed",
           f"page contains raw <script>: {xss in page2}; contains escaped form: {'&lt;script&gt;' in page2}", xss not in page2 and "&lt;script&gt;" in page2)
else:
    record("T7", "Stored XSS payload in the appointment reason", "payload escaped", "no free slot found to test", False)

# ---- T8 login throttling / lockout
o7, _ = client()
code, body, _ = get(o7, "/accounts/login/")
for i in range(5):
    code, body, _ = post(o7, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "youssef.patient", "password": "definitely-wrong"}, "/accounts/login/")
code, body, _ = post(o7, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "youssef.patient", "password": "Patient@2026"}, "/accounts/login/")
record("T8", "Five failed logins, then the correct password", "account temporarily locked",
       f"page says locked: {'locked' in body}", "locked" in body)

# ---- T9 booking outside the doctor's working hours (server-side rule)
o8, _ = client()
code, body, _ = get(o8, "/accounts/login/")
post(o8, "/accounts/login/", {"csrfmiddlewaretoken": token(body), "username": "omar.patient", "password": "Patient@2026"}, "/accounts/login/")
code, page, _ = get(o8, f"/appointments/book/{doc.pk}/")
day = re.search(r'name="date" value="([0-9-]+)"', page).group(1)
before = Appointment.objects.count()
code, body, _ = post(o8, f"/appointments/book/{doc.pk}/", {"csrfmiddlewaretoken": token(page), "date": day, "start_time": "23:00", "reason": "appointment outside working hours"})
record("T9", "Booking a slot outside the doctor's working hours", "refused, no row created",
       f"appointments before={before} after={Appointment.objects.count()}; message shown: {'not available' in body}", Appointment.objects.count() == before)

# ---- T10 HTTP security headers on a normal page
o9, _ = client()
code, _, hdr = get(o9, "/")
need = ["Content-Security-Policy", "X-Frame-Options", "X-Content-Type-Options", "Referrer-Policy", "Permissions-Policy"]
present = [h for h in need if h in hdr]
record("T10", "Security headers on the home page", "all present",
       f"{len(present)}/{len(need)} present: {', '.join(present)}; Server header = {hdr.get('Server')}", len(present) == len(need))

print()
print(f"{sum(1 for r in results if r['result']=='PASS')}/{len(results)} tests passed")
json.dump(results, open("/workspace/security_testing/evidence/manual_tests.json", "w"), indent=2)
