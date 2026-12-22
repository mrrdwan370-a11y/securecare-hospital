from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import DoctorProfile, PatientProfile, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "first_name", "last_name", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name")
    fieldsets = BaseUserAdmin.fieldsets + (("Hospital role", {"fields": ("role", "phone")}),)


@admin.register(PatientProfile)
class PatientProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "gender", "date_of_birth", "created_at")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name")


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "specialty", "qualification", "years_experience", "consultation_fee", "is_available")
    list_filter = ("specialty", "is_available")
    search_fields = ("user__username", "user__first_name", "user__last_name", "clinic")
