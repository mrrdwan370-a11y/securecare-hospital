"""Helper used by the views to write audit log entries."""
import logging

from .models import AuditLog

logger = logging.getLogger("securecare.audit")


def client_ip(request):
    """Client IP address, ignoring a spoofable X-Forwarded-For unless a trusted
    proxy sets it (the app runs behind no proxy in the demo)."""
    return request.META.get("REMOTE_ADDR")


def log_action(request, action, description="", obj=None, severity=AuditLog.Severity.INFO):
    user = getattr(request, "user", None)
    entry = AuditLog.objects.create(
        user=user if (user and user.is_authenticated) else None,
        username_snapshot=(user.username if user and user.is_authenticated else ""),
        action=action,
        description=description[:300],
        model_name=obj.__class__.__name__ if obj is not None else "",
        object_id=str(getattr(obj, "pk", "") or ""),
        ip_address=client_ip(request),
        severity=severity,
    )
    logger.info("%s %s %s", action, entry.username_snapshot, description)
    return entry
