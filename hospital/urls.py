from django.urls import path

from . import views

app_name = "hospital"

urlpatterns = [
    path("specialties/", views.specialty_list, name="specialty_list"),
    path("specialties/<slug:slug>/", views.specialty_detail, name="specialty_detail"),
    path("doctors/", views.doctor_list, name="doctor_list"),
    path("doctors/<int:pk>/", views.doctor_detail, name="doctor_detail"),
]
