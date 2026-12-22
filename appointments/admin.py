from django.contrib import admin

from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ("date", "start_time", "patient", "doctor", "status", "created_at")
    list_filter = ("status", "date", "doctor__specialty")
    search_fields = ("patient__username", "patient__first_name", "doctor__user__first_name")
    date_hierarchy = "date"
    readonly_fields = ("created_at", "updated_at")
