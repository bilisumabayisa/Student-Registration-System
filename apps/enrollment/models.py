"""
Enrollment Models – Cart, Enrollment, Waitlist
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class RegistrationCart(models.Model):
    """Temporary cart for staging course selections before submission."""
    student   = models.OneToOneField('students.StudentProfile', on_delete=models.CASCADE, related_name='cart')
    term      = models.ForeignKey('courses.Term', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'Cart – {self.student.student_id} ({self.term})'


class CartItem(models.Model):
    cart    = models.ForeignKey(RegistrationCart, on_delete=models.CASCADE, related_name='items')
    section = models.ForeignKey('courses.Section', on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('cart', 'section')

    def __str__(self):
        return f'{self.cart.student.student_id} → {self.section}'


class Enrollment(models.Model):
    class Status(models.TextChoices):
        ENROLLED   = 'enrolled',   'Enrolled'
        WAITLISTED = 'waitlisted', 'Waitlisted'
        DROPPED    = 'dropped',    'Dropped'
        WITHDRAWN  = 'withdrawn',  'Withdrawn'
        PENDING    = 'pending',    'Pending Approval'

    student     = models.ForeignKey('students.StudentProfile', on_delete=models.CASCADE, related_name='enrollments')
    section     = models.ForeignKey('courses.Section', on_delete=models.CASCADE, related_name='enrollments')
    status      = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)
    updated_by  = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='enrollment_updates'
    )
    waitlist_position = models.PositiveSmallIntegerField(null=True, blank=True)
    notes       = models.TextField(blank=True)

    class Meta:
        unique_together = ('student', 'section')
        ordering = ['-enrolled_at']

    def __str__(self):
        return f'{self.student.student_id} – {self.section} [{self.status}]'
