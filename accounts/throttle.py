"""Login throttling and temporary account lockout.

A small, dependency-free counter kept in Django's cache. After
``LOGIN_MAX_ATTEMPTS`` failed logins for the same username + IP address, the
pair is locked for ``LOGIN_LOCKOUT_MINUTES`` minutes.

Note for the report: the default cache is per-process memory, which is enough
for a single-instance demo. In production the same code runs against Redis or
Memcached by changing CACHES only.
"""
from django.conf import settings
from django.core.cache import cache

_FAIL = "throttle:fail:{}"
_LOCK = "throttle:lock:{}"


def make_key(username, ip):
    return f"{(username or '').strip().lower()}|{ip or 'unknown'}"


def lock_remaining(key):
    """Seconds left on the lock, or 0 when the key is not locked."""
    value = cache.get(_LOCK.format(key))
    if not value:
        return 0
    return int(value)


def record_failure(key):
    """Count one failed attempt and lock the key when the limit is reached."""
    window = settings.LOGIN_LOCKOUT_MINUTES * 60
    fail_key = _FAIL.format(key)
    attempts = cache.get(fail_key, 0) + 1
    cache.set(fail_key, attempts, timeout=window)
    if attempts >= settings.LOGIN_MAX_ATTEMPTS:
        cache.set(_LOCK.format(key), window, timeout=window)
        cache.delete(fail_key)
        return attempts, True
    return attempts, False


def reset(key):
    cache.delete(_FAIL.format(key))
    cache.delete(_LOCK.format(key))
