from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display  = ('recipient', 'notif_type', 'subject', 'is_read', 'email_sent', 'created_at')
    list_filter   = ('notif_type', 'is_read', 'email_sent')
    search_fields = ('recipient__email', 'subject')
    readonly_fields = ('created_at',)
