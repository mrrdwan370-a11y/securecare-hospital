"""Server-side role checks. Every protected view uses one of these."""
from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def role_required(*roles):
    """Allow the view only for the given roles; everyone else gets 403.

    This is a server-side check: hiding a link in a template is never enough.
    """

    def decorator(view):
        @wraps(view)
        def _wrapped(request, *args, **kwargs):
            user = request.user
            if not user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if user.role not in roles:
                raise PermissionDenied("Your role is not allowed to open this page.")
            return view(request, *args, **kwargs)

        return _wrapped

    return decorator


patient_required = role_required("patient")
doctor_required = role_required("doctor")
admin_required = role_required("admin")
