from django.urls import path

from . import views

app_name = "appointments"

urlpatterns = [
    path("book/<int:doctor_id>/", views.book, name="book"),
    path("mine/", views.my_appointments, name="my_appointments"),
    path("<int:pk>/", views.appointment_detail, name="detail"),
    path("<int:pk>/cancel/", views.cancel, name="cancel"),
]
