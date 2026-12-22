"""Extra HTTP security headers.

Django already sends X-Content-Type-Options, X-Frame-Options and
Referrer-Policy (see settings). This middleware adds the headers that Django
does not send by default and removes the server version banner.
"""

CSP = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "font-src 'self'; "
    "connect-src 'self'; "
    "form-action 'self'; "
    "frame-ancestors 'none'; "
    "object-src 'none'; "
    "base-uri 'self'"
)

PERMISSIONS = "geolocation=(), microphone=(), camera=(), payment=(), usb=()"


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["Content-Security-Policy"] = CSP
        response["Permissions-Policy"] = PERMISSIONS
        response["Cross-Origin-Opener-Policy"] = "same-origin"
        response["Cross-Origin-Resource-Policy"] = "same-origin"
        response["Server"] = "SecureCare"   # never advertise the server version
        if getattr(request, "user", None) is not None and request.user.is_authenticated:
            response.setdefault("Cache-Control", "no-store")
        return response


class ArabicFirstLocaleMiddleware:
    """Keep the interface Arabic unless the visitor has chosen English.

    Django's LocaleMiddleware falls back to the browser's Accept-Language
    header, so a browser that asks for English would get an English interface
    even though the product is Arabic-first. Here the order is: the language
    the visitor picked (cookie, then session), then the project default.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        from django.conf import settings
        from django.utils.translation import activate, get_supported_language_variant

        language = request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME)
        if not language and hasattr(request, "session"):
            language = request.session.get("_language")
        if language:
            try:
                language = get_supported_language_variant(language)
            except ValueError:
                language = None
        if not language:
            language = settings.LANGUAGE_CODE
        activate(language)
        request.LANGUAGE_CODE = language
        return self.get_response(request)
