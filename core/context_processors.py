"""Values every template needs (hospital identity, contact details)."""
from django.conf import settings


def site_context(request):
    return {
        "HOSPITAL_NAME": "SecureCare Hospital",
        "HOSPITAL_NAME_AR": "مستشفى سيكيور كير",
        "HOSPITAL_PHONE": "+20 48 231 0000",
        "HOSPITAL_EMAIL": "info@securecare-hospital.example",
        "HOSPITAL_ADDRESS": "El-Geish Street, Shebin El-Kom, Menoufia, Egypt",
        "LAB_MODE": getattr(settings, "LAB_MODE", False),
        "DEBUG_MODE": settings.DEBUG,
    }


def ui_context(request):
    """Language and theme values the base template needs.

    The theme is stored in a cookie (written by static/js/theme.js) so the
    server can render the correct theme on the very first paint, without a
    flash of the wrong colours.
    """
    from django.utils import translation

    lang = translation.get_language() or "ar"
    theme = request.COOKIES.get("theme", "light")
    if theme not in ("light", "dark"):
        theme = "light"
    return {
        "THEME": theme,
        "LANG_CODE": lang,
        "IS_RTL": lang.startswith("ar"),
    }
