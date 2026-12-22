"""Template filters for the small labels that come from the database as codes."""
from django import template
from django.utils.translation import gettext_lazy as _

register = template.Library()

# Audit log action codes are stored in English (they are stable identifiers,
# also used by the security tests). The interface shows a translated label.
ACTION_LABELS = {
    "admin_area_denied": _("Admin area access denied"),
    "appointment_approve": _("Appointment approved"),
    "appointment_reject": _("Appointment rejected"),
    "appointment_booked": _("Appointment booked"),
    "appointment_cancelled": _("Appointment cancelled"),
    "appointment_status_changed": _("Appointment status changed"),
    "doctor_created": _("Doctor created"),
    "doctor_updated": _("Doctor updated"),
    "idor_attempt_blocked": _("Blocked attempt to open another patient's record"),
    "login_blocked_lockout": _("Login blocked after repeated failures"),
    "login_failed": _("Failed login"),
    "login_success": _("Successful login"),
    "logout": _("Logout"),
    "patient_registered": _("Patient registered"),
    "profile_updated": _("Profile updated"),
    "registration_rejected": _("Registration rejected"),
    "schedule_created": _("Schedule created"),
    "schedule_updated": _("Schedule updated"),
    "specialty_created": _("Specialty created"),
    "specialty_updated": _("Specialty updated"),
    "time_off_created": _("Doctor time off added"),
}


@register.filter
def audit_action(value):
    """Translate an audit action code, falling back to the code itself."""
    return ACTION_LABELS.get(value, value)


# Audit descriptions are stored as English sentences so the log stays readable
# outside the interface (and in the security evidence files). The interface shows
# the same facts in the reader's language; anything unrecognised is shown as-is.
import re  # noqa: E402

_ROLE = {"patient": _("patient"), "doctor": _("doctor"), "admin": _("administrator")}

_PATTERNS = [
    (re.compile(r"^New patient account: (.+)$"), lambda m: _("New patient account: %(who)s") % {"who": m.group(1)}),
    (re.compile(r"^Invalid registration form$"), lambda m: _("Invalid registration form")),
    (re.compile(r"^Locked login attempt: (.*)$"), lambda m: _("Locked login attempt: %(who)s") % {"who": m.group(1)}),
    (re.compile(r"^User (.+) logged in as (\w+)$"),
     lambda m: _("User %(who)s logged in as %(role)s") % {"who": m.group(1), "role": _ROLE.get(m.group(2), m.group(2))}),
    (re.compile(r"^Failed login for (.*)$"), lambda m: _("Failed login for %(who)s") % {"who": m.group(1)}),
    (re.compile(r"^User (.+) logged out$"), lambda m: _("User %(who)s logged out") % {"who": m.group(1)}),
    (re.compile(r"^Patient updated own profile$"), lambda m: _("Patient updated own profile")),
    (re.compile(r"^Patient (.+) booked (.+) on (.+)$"),
     lambda m: _("Patient %(who)s booked %(doctor)s on %(when)s") % {"who": m.group(1), "doctor": m.group(2), "when": m.group(3)}),
    (re.compile(r"^User (.+) tried to open appointment #(\d+) of another user$"),
     lambda m: _("User %(who)s tried to open appointment #%(pk)s of another user") % {"who": m.group(1), "pk": m.group(2)}),
    (re.compile(r"^Patient (.+) cancelled appointment #(\d+)$"),
     lambda m: _("Patient %(who)s cancelled appointment #%(pk)s") % {"who": m.group(1), "pk": m.group(2)}),
    (re.compile(r"^Blocked access to (.+)$"), lambda m: _("Blocked access to %(url)s") % {"url": m.group(1)}),
    (re.compile(r"^User (.+) tried to cancel appointment #(\d+) of another user$"),
     lambda m: _("User %(who)s tried to cancel appointment #%(pk)s of another user") % {"who": m.group(1), "pk": m.group(2)}),
    (re.compile(r"^Appointment (.+)$"), lambda m: _("Appointment %(what)s") % {"what": m.group(1)}),
    (re.compile(r"^Doctor (.+) set appointment #(\d+) to (\w+)$"),
     lambda m: _("Doctor %(who)s set appointment #%(pk)s to %(what)s") % {"who": m.group(1), "pk": m.group(2), "what": _(m.group(3))}),
    (re.compile(r"^Admin set appointment #(\d+) to (\w+)$"),
     lambda m: _("Admin set appointment #%(pk)s to %(what)s") % {"pk": m.group(1), "what": _(m.group(2))}),
]


@register.filter
def audit_model(value):
    """Translate the model name shown in the log's object column."""
    return _(str(value or ""))


@register.filter
def audit_text(value):
    """Render a stored audit description in the current interface language."""
    text = str(value or "")
    for pattern, build in _PATTERNS:
        match = pattern.match(text)
        if match:
            return build(match)
    return text


@register.filter
def audit_user(value):
    """Show who did the action, with the anonymous case translated."""
    text = str(value or "")
    if text in ("", "anonymous"):
        return _("anonymous")
    return text
