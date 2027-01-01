from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display  = ('timestamp', 'actor', 'action', 'target', 'ip_address')
    list_filter   = ('action',)
    search_fields = ('actor__email', 'target', 'ip_address')
    readonly_fields = ('actor', 'action', 'target', 'ip_address', 'user_agent', 'extra_data', 'timestamp')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
