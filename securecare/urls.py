"""Root URL configuration for the SecureCare Hospital Appointment System."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n")),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("hospital/", include("hospital.urls")),
    path("appointments/", include("appointments.urls")),
    path("dashboard/", include("dashboards.urls")),
    path("django-admin/", admin.site.urls),
]

# The isolated security lab exists only when it is switched on explicitly.
if settings.LAB_MODE:
    urlpatterns += [path("lab/", include("securitylab.urls"))]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / "static")

handler403 = "core.views.error_403"
handler404 = "core.views.error_404"
handler500 = "core.views.error_500"
