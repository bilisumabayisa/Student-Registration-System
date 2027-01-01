"""
Audit Log – immutable record of all critical system actions.
"""
from django.db import models
from django.conf import settings


class AuditLog(models.Model):
    class Action(models.TextChoices):
        LOGIN           = 'login',           'User Login'
        LOGOUT          = 'logout',          'User Logout'
        LOGIN_FAILED    = 'login_failed',    'Login Failed'
        ENROLL          = 'enroll',          'Course Enrolled'
        DROP            = 'drop',            'Course Dropped'
        WITHDRAW        = 'withdraw',        'Course Withdrawn'
        WAITLIST        = 'waitlist',        'Added to Waitlist'
        PROFILE_UPDATE  = 'profile_update',  'Profile Updated'
        DOCUMENT_UPLOAD = 'doc_upload',      'Document Uploaded'
        DOCUMENT_REVIEW = 'doc_review',      'Document Reviewed'
        HOLD_PLACED     = 'hold_placed',     'Hold Placed'
        HOLD_LIFTED     = 'hold_lifted',     'Hold Lifted'
        ADMIN_OVERRIDE  = 'admin_override',  'Admin Override'
        PASSWORD_RESET  = 'password_reset',  'Password Reset'

    actor      = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='audit_actions'
    )
    action     = models.CharField(max_length=30, choices=Action.choices)
    target     = models.CharField(max_length=255, blank=True, help_text='Affected object description')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    extra_data = models.JSONField(default=dict, blank=True)
    timestamp  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']
        # No delete permission — logs are immutable
        default_permissions = ('view',)

    def __str__(self):
        return f'[{self.timestamp:%Y-%m-%d %H:%M}] {self.actor} – {self.action} – {self.target}'


def log_action(request, action, target='', extra=None):
    """Helper to create an audit entry from a request."""
    actor = request.user if request.user.is_authenticated else None
    ip    = _get_ip(request)
    ua    = request.META.get('HTTP_USER_AGENT', '')
    AuditLog.objects.create(
        actor=actor, action=action, target=target,
        ip_address=ip, user_agent=ua, extra_data=extra or {}
    )


def _get_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    return xff.split(',')[0].strip() if xff else request.META.get('REMOTE_ADDR')
