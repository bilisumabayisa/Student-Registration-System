from django.db import models
from django.conf import settings


class Notification(models.Model):
    class Type(models.TextChoices):
        ENROLLMENT  = 'enrollment',  'Enrollment Confirmation'
        DROP        = 'drop',        'Course Drop'
        WAITLIST    = 'waitlist',    'Waitlist Update'
        HOLD        = 'hold',        'Account Hold'
        DOCUMENT    = 'document',    'Document Status'
        GENERAL     = 'general',     'General'

    recipient    = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                     related_name='notifications')
    notif_type   = models.CharField(max_length=20, choices=Type.choices, default=Type.GENERAL)
    subject      = models.CharField(max_length=255)
    message      = models.TextField()
    is_read      = models.BooleanField(default=False)
    email_sent   = models.BooleanField(default=False)
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.notif_type}] {self.subject} → {self.recipient.email}'
