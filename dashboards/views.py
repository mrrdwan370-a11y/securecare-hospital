"""The patient and doctor dashboards, plus the role router."""
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST

from accounts.decorators import doctor_required, patient_required
from accounts.models import DoctorProfile, PatientProfile
from appointments.models import Appointment
from appointments.services import BookingError, set_status
from auditlog.utils import log_action
from hospital.models import Holiday, WEEKDAY_AR


def home(request):
    """Send every signed-in user to the dashboard that belongs to their role."""
    if not request.user.is_authenticated:
        return redirect("accounts:login")
    if request.user.is_administrator:
        return redirect("dashboards:staff")
    if request.user.is_doctor:
        return redirect("dashboards:doctor")
    return redirect("dashboards:patient")


@patient_required
def patient_dashboard(request):
    today = timezone.localdate()
    mine = Appointment.objects.filter(patient=request.user).select_related(
        "doctor__user", "doctor__specialty"
    )
    upcoming = [a for a in mine if a.is_active and a.date >= today][:5]
    past = [a for a in mine if not (a.is_active and a.date >= today)][:5]
    profile, _ = PatientProfile.objects.get_or_create(user=request.user)

    return render(
        request,
        "dashboards/patient.html",
        {
            "upcoming": upcoming,
            "past": past,
            "profile": profile,
            "stats": {
                "total": mine.count(),
                "pending": mine.filter(status=Appointment.Status.PENDING).count(),
                "approved": mine.filter(status=Appointment.Status.APPROVED).count(),
                "completed": mine.filter(status=Appointment.Status.COMPLETED).count(),
            },
        },
    )


def _doctor_or_403(request):
    try:
        return request.user.doctor_profile
    except DoctorProfile.DoesNotExist as exc:
        raise PermissionDenied("No doctor profile is linked to this account.") from exc


@doctor_required
def doctor_dashboard(request):
    doctor = _doctor_or_403(request)
    today = timezone.localdate()
    appointments = Appointment.objects.filter(doctor=doctor).select_related("patient")

    today_list = appointments.filter(date=today).exclude(
        status__in=[Appointment.Status.CANCELLED, Appointment.Status.REJECTED]
    ).order_by("start_time")
    pending = appointments.filter(status=Appointment.Status.PENDING).order_by("date", "start_time")
    upcoming = appointments.filter(
        date__gte=today, status__in=[Appointment.Status.PENDING, Appointment.Status.APPROVED]
    ).order_by("date", "start_time")[:5]

    return render(
        request,
        "dashboards/doctor.html",
        {
            "doctor": doctor,
            "today_list": today_list,
            "pending": pending,
            "upcoming": upcoming,
            "schedules": doctor.schedules.filter(is_active=True).order_by("day_of_week", "start_time"),
            "stats": {
                "today": today_list.count(),
                "pending": pending.count(),
                "approved": appointments.filter(status=Appointment.Status.APPROVED).count(),
                "completed": appointments.filter(status=Appointment.Status.COMPLETED).count(),
            },
        },
    )


@doctor_required
def doctor_appointments(request):
    doctor = _doctor_or_403(request)
    status = request.GET.get("status", "")
    appointments = Appointment.objects.filter(doctor=doctor).select_related("patient")
    if status in dict(Appointment.Status.choices):
        appointments = appointments.filter(status=status)
    day = request.GET.get("date", "")
    if day:
        appointments = appointments.filter(date=day)
    return render(
        request,
        "dashboards/doctor_appointments.html",
        {"appointments": appointments.order_by("-date", "-start_time"), "status": status, "day": day},
    )


@doctor_required
@require_POST
def doctor_appointment_action(request, pk, action):
    _doctor_or_403(request)
    appointment = get_object_or_404(Appointment, pk=pk)
    mapping = {
        "approve": Appointment.Status.APPROVED,
        "reject": Appointment.Status.REJECTED,
        "complete": Appointment.Status.COMPLETED,
        "cancel": Appointment.Status.CANCELLED,
    }
    if action not in mapping:
        raise PermissionDenied("Unknown action.")
    try:
        set_status(appointment, mapping[action], request.user)
    except BookingError as exc:
        messages.error(request, str(exc))
    else:
        log_action(request, f"appointment_{action}",
                   f"Doctor {request.user.username} set appointment #{pk} to {mapping[action]}",
                   obj=appointment)
        messages.success(request, _("Appointment #%(pk)s is now %(what)s.") % {"pk": pk, "what": _(mapping[action])})
    return redirect("dashboards:doctor_appointments")


@doctor_required
def doctor_schedule(request):
    doctor = _doctor_or_403(request)
    schedules = doctor.schedules.order_by("day_of_week", "start_time")
    by_day = {}
    for schedule in schedules:
        by_day.setdefault(schedule.day_of_week, []).append(schedule)
    ordered = [(day, WEEKDAY_AR[day], by_day.get(day, [])) for day in sorted(by_day)]
    time_off = doctor.time_off.order_by("-start_date")[:10]
    holidays = Holiday.objects.filter(date__gte=timezone.localdate(), is_active=True)[:10]
    return render(
        request,
        "dashboards/doctor_schedule.html",
        {"doctor": doctor, "ordered": ordered, "time_off": time_off, "holidays": holidays},
    )
