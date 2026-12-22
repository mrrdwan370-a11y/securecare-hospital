"""Administrator dashboard and the management sections.

Every view here is protected twice: by the staff mixin (server-side role
check) and by the AdminAccessAuditMiddleware that logs any blocked attempt.
"""
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from accounts.models import DoctorProfile, PatientProfile, User
from appointments.models import Appointment
from appointments.services import BookingError, set_status
from auditlog.models import AuditLog
from auditlog.utils import log_action
from hospital.forms import DoctorScheduleForm, DoctorTimeOffForm, HolidayForm, SpecialtyForm
from hospital.models import DoctorSchedule, DoctorTimeOff, Holiday, Specialty

from .forms import DoctorForm


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Only the administrator role may continue; everyone else gets 403."""

    raise_exception = True

    def test_func(self):
        return self.request.user.is_authenticated and self.request.user.is_administrator


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------
def staff_dashboard(request):
    if not (request.user.is_authenticated and request.user.is_administrator):
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied("Administrator area.")

    today = timezone.localdate()
    appointments = Appointment.objects.all()
    context = {
        "stats": {
            "patients": User.objects.filter(role=User.Role.PATIENT).count(),
            "doctors": DoctorProfile.objects.count(),
            "specialties": Specialty.objects.filter(is_active=True).count(),
            "appointments": appointments.count(),
            "pending": appointments.filter(status=Appointment.Status.PENDING).count(),
            "approved": appointments.filter(status=Appointment.Status.APPROVED).count(),
            "completed": appointments.filter(status=Appointment.Status.COMPLETED).count(),
            "today": appointments.filter(date=today).count(),
        },
        "recent_appointments": appointments.select_related("patient", "doctor__user")[:8],
        "recent_logs": AuditLog.objects.all()[:8],
        "pending_requests": appointments.filter(status=Appointment.Status.PENDING)
        .select_related("patient", "doctor__user")[:6],
    }
    return render(request, "dashboards/admin/dashboard.html", context)


# ---------------------------------------------------------------------------
# Generic create / update / delete helpers
# ---------------------------------------------------------------------------
class BaseCreate(StaffRequiredMixin, CreateView):
    template_name = "dashboards/admin/form.html"
    list_url = None
    audit_verb = "created"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(self.request, f"{self.model._meta.model_name}_{self.audit_verb}",
                   f"{self.model._meta.verbose_name}: {self.object}", obj=self.object)
        messages.success(self.request, _("%(what)s saved.") % {"what": _(str(self.model._meta.verbose_name))})
        return response


class BaseUpdate(StaffRequiredMixin, UpdateView):
    template_name = "dashboards/admin/form.html"
    audit_verb = "updated"

    def form_valid(self, form):
        response = super().form_valid(form)
        log_action(self.request, f"{self.model._meta.model_name}_{self.audit_verb}",
                   f"{self.model._meta.verbose_name}: {self.object}", obj=self.object)
        messages.success(self.request, _("%(what)s updated.") % {"what": _(str(self.model._meta.verbose_name))})
        return response


class BaseDelete(StaffRequiredMixin, DeleteView):
    template_name = "dashboards/admin/confirm_delete.html"
    protected_message = "This record is still used by other data and cannot be deleted."

    def form_valid(self, form):
        label = str(self.object)
        try:
            response = super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, self.protected_message)
            return redirect(self.success_url)
        log_action(self.request, f"{self.model._meta.model_name}_deleted",
                   f"Deleted {self.model._meta.verbose_name}: {label}")
        messages.success(self.request, _("Deleted: %(what)s") % {"what": _(str(label))})
        return response


# ---------------------------------------------------------------------------
# Specialties
# ---------------------------------------------------------------------------
class SpecialtyList(StaffRequiredMixin, ListView):
    model = Specialty
    template_name = "dashboards/admin/specialties.html"
    context_object_name = "specialties"

    def get_queryset(self):
        qs = Specialty.objects.annotate(doctor_count=Count("doctors"))
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(name_en__icontains=q) | Q(name_ar__icontains=q))
        return qs


class SpecialtyCreate(BaseCreate):
    model = Specialty
    form_class = SpecialtyForm
    success_url = reverse_lazy("dashboards:staff_specialties")


class SpecialtyUpdate(BaseUpdate):
    model = Specialty
    form_class = SpecialtyForm
    success_url = reverse_lazy("dashboards:staff_specialties")


class SpecialtyDelete(BaseDelete):
    model = Specialty
    success_url = reverse_lazy("dashboards:staff_specialties")
    protected_message = "This specialty still has doctors assigned. Move them first."


# ---------------------------------------------------------------------------
# Doctors
# ---------------------------------------------------------------------------
class DoctorList(StaffRequiredMixin, ListView):
    model = DoctorProfile
    template_name = "dashboards/admin/doctors.html"
    context_object_name = "doctors"

    def get_queryset(self):
        qs = DoctorProfile.objects.select_related("user", "specialty")
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(user__first_name__icontains=q)
                | Q(user__last_name__icontains=q)
                | Q(user__username__icontains=q)
                | Q(specialty__name_en__icontains=q)
            )
        specialty = self.request.GET.get("specialty", "")
        if specialty:
            qs = qs.filter(specialty__slug=specialty)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["specialties"] = Specialty.objects.all()
        ctx["q"] = self.request.GET.get("q", "")
        ctx["selected_specialty"] = self.request.GET.get("specialty", "")
        return ctx


class DoctorCreate(BaseCreate):
    model = DoctorProfile
    form_class = DoctorForm
    success_url = reverse_lazy("dashboards:staff_doctors")
    audit_verb = "created"


class DoctorUpdate(BaseUpdate):
    model = DoctorProfile
    form_class = DoctorForm
    success_url = reverse_lazy("dashboards:staff_doctors")


# ---------------------------------------------------------------------------
# Schedules and time off
# ---------------------------------------------------------------------------
class ScheduleList(StaffRequiredMixin, ListView):
    model = DoctorSchedule
    template_name = "dashboards/admin/schedules.html"
    context_object_name = "schedules"

    def get_queryset(self):
        qs = DoctorSchedule.objects.select_related("doctor__user", "doctor__specialty")
        doctor = self.request.GET.get("doctor", "")
        if doctor.isdigit():
            qs = qs.filter(doctor_id=doctor)
        return qs.order_by("doctor__user__first_name", "day_of_week", "start_time")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["doctors"] = DoctorProfile.objects.select_related("user")
        ctx["selected_doctor"] = self.request.GET.get("doctor", "")
        return ctx


class ScheduleCreate(BaseCreate):
    model = DoctorSchedule
    form_class = DoctorScheduleForm
    success_url = reverse_lazy("dashboards:staff_schedules")


class ScheduleUpdate(BaseUpdate):
    model = DoctorSchedule
    form_class = DoctorScheduleForm
    success_url = reverse_lazy("dashboards:staff_schedules")


class ScheduleDelete(BaseDelete):
    model = DoctorSchedule
    success_url = reverse_lazy("dashboards:staff_schedules")


class TimeOffList(StaffRequiredMixin, ListView):
    model = DoctorTimeOff
    template_name = "dashboards/admin/time_off.html"
    context_object_name = "entries"

    def get_queryset(self):
        return DoctorTimeOff.objects.select_related("doctor__user").order_by("-start_date")


class TimeOffCreate(BaseCreate):
    model = DoctorTimeOff
    form_class = DoctorTimeOffForm
    success_url = reverse_lazy("dashboards:staff_time_off")


class TimeOffDelete(BaseDelete):
    model = DoctorTimeOff
    success_url = reverse_lazy("dashboards:staff_time_off")


# ---------------------------------------------------------------------------
# Holidays
# ---------------------------------------------------------------------------
class HolidayList(StaffRequiredMixin, ListView):
    model = Holiday
    template_name = "dashboards/admin/holidays.html"
    context_object_name = "holidays"

    def get_queryset(self):
        return Holiday.objects.all().order_by("-date")


class HolidayCreate(BaseCreate):
    model = Holiday
    form_class = HolidayForm
    success_url = reverse_lazy("dashboards:staff_holidays")


class HolidayUpdate(BaseUpdate):
    model = Holiday
    form_class = HolidayForm
    success_url = reverse_lazy("dashboards:staff_holidays")


class HolidayDelete(BaseDelete):
    model = Holiday
    success_url = reverse_lazy("dashboards:staff_holidays")


# ---------------------------------------------------------------------------
# Patients
# ---------------------------------------------------------------------------
class PatientList(StaffRequiredMixin, ListView):
    model = User
    template_name = "dashboards/admin/patients.html"
    context_object_name = "patients"
    paginate_by = 20

    def get_queryset(self):
        qs = User.objects.filter(role=User.Role.PATIENT).annotate(
            appointment_count=Count("appointments")
        )
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(username__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(email__icontains=q)
                | Q(phone__icontains=q)
            )
        return qs.order_by("-date_joined")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        return ctx


@require_POST
def toggle_user_active(request, pk):
    if not (request.user.is_authenticated and request.user.is_administrator):
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied("Administrator area.")
    user = get_object_or_404(User, pk=pk)
    if user.is_administrator:
        messages.error(request, _("You cannot deactivate an administrator account."))
    else:
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        log_action(request, "account_toggled",
                   f"{'Activated' if user.is_active else 'Deactivated'} account {user.username}",
                   obj=user, severity=AuditLog.Severity.WARNING)
        messages.success(request, _("Account %(who)s is now %(state)s.") % {"who": user.username, "state": _("active") if user.is_active else _("disabled")})
    return redirect(request.META.get("HTTP_REFERER") or "dashboards:staff_patients")


# ---------------------------------------------------------------------------
# Appointments
# ---------------------------------------------------------------------------
class AppointmentList(StaffRequiredMixin, ListView):
    model = Appointment
    template_name = "dashboards/admin/appointments.html"
    context_object_name = "appointments"
    paginate_by = 25

    def get_queryset(self):
        qs = Appointment.objects.select_related("patient", "doctor__user", "doctor__specialty")
        status = self.request.GET.get("status", "")
        if status in dict(Appointment.Status.choices):
            qs = qs.filter(status=status)
        doctor = self.request.GET.get("doctor", "")
        if doctor.isdigit():
            qs = qs.filter(doctor_id=doctor)
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(
                Q(patient__username__icontains=q)
                | Q(patient__first_name__icontains=q)
                | Q(doctor__user__first_name__icontains=q)
                | Q(doctor__user__last_name__icontains=q)
            )
        day = self.request.GET.get("date", "")
        if day:
            qs = qs.filter(date=day)
        return qs.order_by("-date", "-start_time")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["statuses"] = Appointment.Status.choices
        ctx["doctors"] = DoctorProfile.objects.select_related("user")
        ctx["current_status"] = self.request.GET.get("status", "")
        ctx["selected_doctor"] = self.request.GET.get("doctor", "")
        ctx["q"] = self.request.GET.get("q", "")
        ctx["day"] = self.request.GET.get("date", "")
        return ctx


@require_POST
def appointment_status(request, pk):
    if not (request.user.is_authenticated and request.user.is_administrator):
        from django.core.exceptions import PermissionDenied

        raise PermissionDenied("Administrator area.")
    appointment = get_object_or_404(Appointment, pk=pk)
    new_status = request.POST.get("status", "")
    try:
        set_status(appointment, new_status, request.user)
    except BookingError as exc:
        messages.error(request, str(exc))
    else:
        log_action(request, "appointment_status_changed",
                   f"Admin set appointment #{pk} to {new_status}", obj=appointment)
        messages.success(request, _("Appointment #%(pk)s is now %(what)s.") % {"pk": pk, "what": _(new_status)})
    return redirect(request.META.get("HTTP_REFERER") or "dashboards:staff_appointments")


# ---------------------------------------------------------------------------
# Audit log
# ---------------------------------------------------------------------------
class AuditLogList(StaffRequiredMixin, ListView):
    model = AuditLog
    template_name = "dashboards/admin/logs.html"
    context_object_name = "logs"
    paginate_by = 50

    def get_queryset(self):
        qs = AuditLog.objects.select_related("user")
        severity = self.request.GET.get("severity", "")
        if severity in dict(AuditLog.Severity.choices):
            qs = qs.filter(severity=severity)
        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(action__icontains=q) | Q(description__icontains=q) | Q(username_snapshot__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["severities"] = AuditLog.Severity.choices
        ctx["current_severity"] = self.request.GET.get("severity", "")
        ctx["q"] = self.request.GET.get("q", "")
        return ctx
