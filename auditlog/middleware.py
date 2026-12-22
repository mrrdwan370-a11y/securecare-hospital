"""Log every attempt to reach the administrator area (successful or not)."""
from .models import AuditLog
from .utils import log_action


class AdminAccessAuditMiddleware:
    PROTECTED_PREFIXES = ("/dashboard/staff/", "/django-admin/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path.startswith(self.PROTECTED_PREFIXES):
            user = getattr(request, "user", None)
            allowed = bool(user and user.is_authenticated and user.is_administrator)
            if not allowed:
                log_action(
                    request,
                    "admin_area_denied",
                    f"Blocked access to {path}",
                    severity=AuditLog.Severity.WARNING,
                )
        return self.get_response(request)
