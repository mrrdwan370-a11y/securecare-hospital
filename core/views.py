"""Public pages: home, contact, and the error handlers."""
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from accounts.models import DoctorProfile
from auditlog.utils import log_action
from hospital.models import Specialty

from .forms import ContactForm


def home(request):
    specialties = Specialty.objects.filter(is_active=True).order_by("name_en")[:10]
    doctors = (
        DoctorProfile.objects.filter(is_available=True, specialty__is_active=True)
        .select_related("user", "specialty")
        .order_by("user__first_name")[:6]
    )
    return render(request, "core/home.html", {"specialties": specialties, "doctors": doctors})


@require_http_methods(["GET", "POST"])
def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            form.save()
            log_action(request, "contact_message", "Public contact form submitted")
            messages.success(request, _("Your message was received. The hospital will contact you."))
            return redirect("core:contact")
        messages.error(request, _("Please correct the errors in the form."))
    return render(request, "core/contact.html", {"form": form})


def error_403(request, exception=None):
    return render(request, "errors/403.html", status=403)


def error_404(request, exception=None):
    return render(request, "errors/404.html", status=404)


def error_500(request):
    return render(request, "errors/500.html", status=500)
