"""Register, log in (with throttling), log out, edit own profile."""
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods

from auditlog.models import AuditLog
from auditlog.utils import client_ip, log_action

from . import throttle
from .forms import PatientProfileForm, PatientRegistrationForm, SecureAuthenticationForm
from .models import PatientProfile


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboards:home")
    form = PatientRegistrationForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            log_action(request, "patient_registered", f"New patient account: {user.username}", obj=user)
            messages.success(request, _("Your account was created. You can log in now."))
            return redirect("accounts:login")
        log_action(request, "registration_rejected", "Invalid registration form",
                   severity=AuditLog.Severity.WARNING)
    return render(request, "accounts/register.html", {"form": form})


@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboards:home")

    form = SecureAuthenticationForm(request, data=request.POST or None)
    next_url = request.GET.get("next") or request.POST.get("next") or ""
    key = throttle.make_key(request.POST.get("username", ""), client_ip(request))

    if request.method == "POST":
        locked = throttle.lock_remaining(key)
        if locked:
            minutes = max(1, locked // 60)
            messages.error(
                request,
                f"Too many failed attempts. This account is locked for about {minutes} minute(s).",
            )
            log_action(request, "login_blocked_lockout", f"Locked login attempt: {request.POST.get('username','')}",
                       severity=AuditLog.Severity.WARNING)
        elif form.is_valid():
            user = form.get_user()
            if not user.is_active:
                messages.error(request, _("This account is deactivated. Contact the hospital administration."))
            else:
                auth_login(request, user)
                throttle.reset(key)
                log_action(request, "login_success", f"User {user.username} logged in as {user.role}")
                if next_url.startswith("/"):
                    return redirect(next_url)
                return redirect("dashboards:home")
        else:
            attempts, just_locked = throttle.record_failure(key)
            log_action(request, "login_failed", f"Failed login for {request.POST.get('username','')}",
                       severity=AuditLog.Severity.WARNING)
            if just_locked:
                messages.error(request, _("Too many failed attempts. The account is now locked for a few minutes."))
            else:
                remaining = max(0, 5 - attempts)
                messages.error(request, _("Wrong username or password. %(n)s attempt(s) left before a temporary lock.") % {"n": remaining})

    return render(request, "accounts/login.html", {"form": form, "next": next_url})


@login_required
@require_http_methods(["POST"])
def logout_view(request):
    log_action(request, "logout", f"User {request.user.username} logged out")
    auth_logout(request)
    messages.info(request, _("You have been logged out."))
    return redirect("core:home")


@login_required
@require_http_methods(["GET", "POST"])
def profile_view(request):
    if not request.user.is_patient:
        # Doctors and administrators edit their data from their own sections.
        return redirect("dashboards:home")
    profile, _ = PatientProfile.objects.get_or_create(user=request.user)
    form = PatientProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        log_action(request, "profile_updated", "Patient updated own profile", obj=request.user)
        messages.success(request, _("Your profile was updated."))
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form, "profile": profile})
