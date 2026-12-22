"""The isolated, deliberately vulnerable demonstration endpoint.

Design rules that keep the rest of the application safe:
  * it lives in its own app, its own table (LabUser, fake data only) and its own
    URL prefix (/lab/);
  * the whole URL prefix is registered only when settings.LAB_MODE is True, so
    the code cannot be reached at all in a normal run;
  * every view refuses any client that is not on the local machine;
  * it never touches the real authentication tables, so no real account can be
    attacked through it.
"""
import logging

from django.conf import settings
from django.core.exceptions import PermissionDenied
from django.db import connection
from django.http import HttpResponseForbidden
from django.shortcuts import render

from .models import LabUser

logger = logging.getLogger("securecare.lab")

LOCAL_ADDRESSES = {"127.0.0.1", "::1", "localhost"}


def _local_only(request):
    if not settings.LAB_MODE:
        raise PermissionDenied("The security lab is disabled.")
    if request.META.get("REMOTE_ADDR") not in LOCAL_ADDRESSES:
        logger.warning("Blocked remote access to the security lab from %s", request.META.get("REMOTE_ADDR"))
        raise PermissionDenied("The security lab accepts local connections only.")


def lab_index(request):
    _local_only(request)
    return render(request, "securitylab/index.html", {"rows": LabUser.objects.all()})


def lab_search_vulnerable(request):
    """DELIBERATELY VULNERABLE: builds SQL by string formatting.

    Used only to demonstrate SQL injection with sqlmap against localhost.
    """
    _local_only(request)
    username = request.GET.get("username", "")
    # VULNERABLE BY DESIGN - never copy this pattern into real code.
    sql = (
        "SELECT id, username, full_name, role FROM securitylab_labuser "
        "WHERE username = '%s'" % username
    )
    logger.info("LAB vulnerable query: %s", sql)
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql)
            rows = cursor.fetchall()
        error = ""
    except Exception as exc:  # noqa: BLE001 - the error is shown on purpose
        rows = []
        error = str(exc)
        logger.info("LAB query error: %s", error)
    return render(
        request,
        "securitylab/result.html",
        {"rows": rows, "error": error, "sql": sql, "username": username, "mode": "vulnerable"},
    )


def lab_search_safe(request):
    """The same feature written safely: a parameterised query."""
    _local_only(request)
    username = request.GET.get("username", "")
    rows = (
        LabUser.objects.filter(username=username)
        .values_list("id", "username", "full_name", "role")
    )
    return render(
        request,
        "securitylab/result.html",
        {"rows": list(rows), "error": "", "sql": "SELECT ... WHERE username = %s  (parameterised)",
         "username": username, "mode": "safe"},
    )
