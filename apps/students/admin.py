from django.contrib import admin
from .models import Department, Program, StudentProfile, EmergencyContact, StudentDocument, StudentHold, ProfileChangeRequest


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'duration_years')
    list_filter  = ('department',)
    search_fields = ('code', 'name')


class EmergencyContactInline(admin.TabularInline):
    model = EmergencyContact
    extra = 1


class DocumentInline(admin.TabularInline):
    model = StudentDocument
    extra = 0
    readonly_fields = ('uploaded_at',)


class HoldInline(admin.TabularInline):
    model = StudentHold
    extra = 0
    readonly_fields = ('placed_at',)


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display  = ('student_id', 'user', 'program', 'department', 'level', 'enrollment_status', 'has_hold')
    list_filter   = ('enrollment_status', 'level', 'department', 'program')
    search_fields = ('student_id', 'user__first_name', 'user__last_name', 'user__email')
    inlines       = [EmergencyContactInline, DocumentInline, HoldInline]
    readonly_fields = ('created_at', 'updated_at')


@admin.register(StudentHold)
class StudentHoldAdmin(admin.ModelAdmin):
    list_display = ('student', 'hold_type', 'is_active', 'placed_by', 'placed_at')
    list_filter  = ('hold_type', 'is_active')


@admin.register(ProfileChangeRequest)
class ProfileChangeRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'field_name', 'status', 'requested_at', 'reviewed_by')
    list_filter  = ('status',)
    readonly_fields = ('requested_at', 'reviewed_at')
