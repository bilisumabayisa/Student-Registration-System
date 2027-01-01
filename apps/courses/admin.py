from django.contrib import admin
from .models import Course, Term, Section, Classroom


@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'start_date', 'end_date', 'status', 'is_registration_open')
    list_filter  = ('status',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display  = ('code', 'title', 'credit_hours', 'department', 'is_active')
    list_filter   = ('department', 'is_active')
    search_fields = ('code', 'title')
    filter_horizontal = ('prerequisites', 'corequisites')


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'instructor', 'classroom', 'day_of_week',
                    'start_time', 'end_time', 'enrolled_count', 'max_capacity', 'is_full')
    list_filter  = ('term', 'course__department')
    search_fields = ('course__code', 'course__title', 'instructor__email')


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ('name', 'building', 'capacity')
