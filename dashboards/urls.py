from django.urls import path

from . import admin_views, views

app_name = "dashboards"

urlpatterns = [
    path("", views.home, name="home"),
    # Patient
    path("patient/", views.patient_dashboard, name="patient"),
    # Doctor
    path("doctor/", views.doctor_dashboard, name="doctor"),
    path("doctor/appointments/", views.doctor_appointments, name="doctor_appointments"),
    path("doctor/appointments/<int:pk>/<str:action>/", views.doctor_appointment_action,
         name="doctor_appointment_action"),
    path("doctor/schedule/", views.doctor_schedule, name="doctor_schedule"),
    # Administrator
    path("staff/", admin_views.staff_dashboard, name="staff"),
    path("staff/patients/", admin_views.PatientList.as_view(), name="staff_patients"),
    path("staff/users/<int:pk>/toggle/", admin_views.toggle_user_active, name="staff_toggle_user"),
    path("staff/doctors/", admin_views.DoctorList.as_view(), name="staff_doctors"),
    path("staff/doctors/new/", admin_views.DoctorCreate.as_view(), name="staff_doctor_create"),
    path("staff/doctors/<int:pk>/edit/", admin_views.DoctorUpdate.as_view(), name="staff_doctor_update"),
    path("staff/specialties/", admin_views.SpecialtyList.as_view(), name="staff_specialties"),
    path("staff/specialties/new/", admin_views.SpecialtyCreate.as_view(), name="staff_specialty_create"),
    path("staff/specialties/<int:pk>/edit/", admin_views.SpecialtyUpdate.as_view(), name="staff_specialty_update"),
    path("staff/specialties/<int:pk>/delete/", admin_views.SpecialtyDelete.as_view(), name="staff_specialty_delete"),
    path("staff/schedules/", admin_views.ScheduleList.as_view(), name="staff_schedules"),
    path("staff/schedules/new/", admin_views.ScheduleCreate.as_view(), name="staff_schedule_create"),
    path("staff/schedules/<int:pk>/edit/", admin_views.ScheduleUpdate.as_view(), name="staff_schedule_update"),
    path("staff/schedules/<int:pk>/delete/", admin_views.ScheduleDelete.as_view(), name="staff_schedule_delete"),
    path("staff/time-off/", admin_views.TimeOffList.as_view(), name="staff_time_off"),
    path("staff/time-off/new/", admin_views.TimeOffCreate.as_view(), name="staff_time_off_create"),
    path("staff/time-off/<int:pk>/delete/", admin_views.TimeOffDelete.as_view(), name="staff_time_off_delete"),
    path("staff/holidays/", admin_views.HolidayList.as_view(), name="staff_holidays"),
    path("staff/holidays/new/", admin_views.HolidayCreate.as_view(), name="staff_holiday_create"),
    path("staff/holidays/<int:pk>/edit/", admin_views.HolidayUpdate.as_view(), name="staff_holiday_update"),
    path("staff/holidays/<int:pk>/delete/", admin_views.HolidayDelete.as_view(), name="staff_holiday_delete"),
    path("staff/appointments/", admin_views.AppointmentList.as_view(), name="staff_appointments"),
    path("staff/appointments/<int:pk>/status/", admin_views.appointment_status, name="staff_appointment_status"),
    path("staff/logs/", admin_views.AuditLogList.as_view(), name="staff_logs"),
]
