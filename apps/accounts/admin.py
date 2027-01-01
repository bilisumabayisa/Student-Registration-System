from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, PasswordResetToken, MFACode


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('email', 'username', 'get_full_name', 'role', 'is_active', 'mfa_enabled', 'last_activity')
    list_filter  = ('role', 'is_active', 'mfa_enabled')
    search_fields = ('email', 'username', 'first_name', 'last_name')
    ordering = ('last_name', 'first_name')

    fieldsets = (
        (None,            {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('username', 'first_name', 'last_name')}),
        ('Role & Access', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('MFA',           {'fields': ('mfa_enabled', 'mfa_secret')}),
        ('Metadata',      {'fields': ('date_joined', 'last_login', 'last_login_ip', 'last_activity')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'first_name', 'last_name', 'role', 'password1', 'password2'),
        }),
    )
    readonly_fields = ('date_joined', 'last_login', 'last_login_ip', 'last_activity')


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'expires_at', 'used')
    list_filter  = ('used',)
    readonly_fields = ('token', 'created_at')


@admin.register(MFACode)
class MFACodeAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'expires_at', 'verified')
    readonly_fields = ('code', 'created_at')
