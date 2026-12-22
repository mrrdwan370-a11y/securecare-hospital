from django.urls import path

from . import views

app_name = "securitylab"

urlpatterns = [
    path("", views.lab_index, name="index"),
    path("vulnerable/", views.lab_search_vulnerable, name="vulnerable"),
    path("safe/", views.lab_search_safe, name="safe"),
]
