from django.contrib import admin
from .models import Enrollment, RegistrationCart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0


@admin.register(RegistrationCart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('student', 'term', 'updated_at')
    inlines      = [CartItemInline]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display  = ('student', 'section', 'status', 'waitlist_position', 'enrolled_at')
    list_filter   = ('status', 'section__term')
    search_fields = ('student__student_id', 'student__user__first_name',
                     'student__user__last_name', 'section__course__code')
    readonly_fields = ('enrolled_at', 'updated_at')
