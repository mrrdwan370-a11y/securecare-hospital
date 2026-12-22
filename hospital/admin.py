from django.contrib import admin

from .models import DoctorSchedule, DoctorTimeOff, Holiday, Specialty


@admin.register(Specialty)
class SpecialtyAdmin(admin.ModelAdmin):
    list_display = ("name_en", "name_ar", "icon", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name_en", "name_ar")
    prepopulated_fields = {"slug": ("name_en",)}


@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = ("doctor", "day_of_week", "start_time", "end_time", "slot_duration",
                    "max_appointments", "is_active")
    list_filter = ("day_of_week", "is_active", "doctor__specialty")
    search_fields = ("doctor__user__first_name", "doctor__user__last_name")


@admin.register(DoctorTimeOff)
class DoctorTimeOffAdmin(admin.ModelAdmin):
    list_display = ("doctor", "start_date", "end_date", "kind")
    list_filter = ("kind",)


@admin.register(Holiday)
class HolidayAdmin(admin.ModelAdmin):
    list_display = ("date", "name_en", "name_ar", "is_active")
    list_filter = ("is_active",)
