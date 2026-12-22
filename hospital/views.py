"""Public browsing: specialties and doctors."""
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, render

from accounts.models import DoctorProfile

from .models import DoctorSchedule, Specialty


def specialty_list(request):
    specialties = Specialty.objects.filter(is_active=True).annotate(
        doctor_count=Count("doctors", filter=Q(doctors__is_available=True))
    )
    return render(request, "hospital/specialty_list.html", {"specialties": specialties})


def specialty_detail(request, slug):
    specialty = get_object_or_404(Specialty, slug=slug, is_active=True)
    doctors = (
        DoctorProfile.objects.filter(specialty=specialty, is_available=True)
        .select_related("user")
        .prefetch_related(Prefetch("schedules", queryset=DoctorSchedule.objects.filter(is_active=True)))
    )
    return render(request, "hospital/specialty_detail.html", {"specialty": specialty, "doctors": doctors})


def doctor_list(request):
    doctors = DoctorProfile.objects.filter(
        is_available=True, specialty__is_active=True
    ).select_related("user", "specialty")

    specialty_slug = request.GET.get("specialty", "").strip()
    query = request.GET.get("q", "").strip()
    if specialty_slug:
        doctors = doctors.filter(specialty__slug=specialty_slug)
    if query:
        doctors = doctors.filter(
            Q(user__first_name__icontains=query)
            | Q(user__last_name__icontains=query)
            | Q(specialty__name_en__icontains=query)
            | Q(specialty__name_ar__icontains=query)
            | Q(clinic__icontains=query)
        )

    doctors = doctors.order_by("specialty__name_en", "user__first_name")
    paginator = Paginator(doctors, 9)
    page = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "hospital/doctor_list.html",
        {
            "page_obj": page,
            "doctors": page.object_list,
            "specialties": Specialty.objects.filter(is_active=True),
            "selected_specialty": specialty_slug,
            "query": query,
        },
    )


def doctor_detail(request, pk):
    doctor = get_object_or_404(
        DoctorProfile.objects.select_related("user", "specialty"), pk=pk, is_available=True
    )
    schedules = doctor.schedules.filter(is_active=True).order_by("day_of_week", "start_time")
    return render(request, "hospital/doctor_detail.html", {"doctor": doctor, "schedules": schedules})
