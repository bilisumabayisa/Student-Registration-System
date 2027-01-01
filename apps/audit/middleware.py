"""
Audit Middleware – logs login/logout events automatically.
"""
from django.contrib.auth.signals import user_logged_in, user_logged_out, user_login_failed
from django.dispatch import receiver
from .models import AuditLog, _get_ip


@receiver(user_logged_in)
def on_login(sender, request, user, **kwargs):
    AuditLog.objects.create(
        actor=user, action=AuditLog.Action.LOGIN,
        target=user.email,
        ip_address=_get_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
    )


@receiver(user_logged_out)
def on_logout(sender, request, user, **kwargs):
    if user:
        AuditLog.objects.create(
            actor=user, action=AuditLog.Action.LOGOUT,
            target=user.email,
            ip_address=_get_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
        )


@receiver(user_login_failed)
def on_login_failed(sender, credentials, request, **kwargs):
    AuditLog.objects.create(
        action=AuditLog.Action.LOGIN_FAILED,
        target=credentials.get('email', ''),
        ip_address=_get_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        extra_data={'username': credentials.get('email', '')},
    )


class AuditLogMiddleware:
    """Passthrough middleware – actual logging is done via signals above."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)
