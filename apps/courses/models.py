"""
Courses Models – Course Catalog, Terms, Sections, Schedules, Prerequisites
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class Term(models.Model):
    class Status(models.TextChoices):
        UPCOMING = 'upcoming', 'Upcoming'
        ACTIVE   = 'active',   'Active'
        CLOSED   = 'closed',   'Closed'

    name       = models.CharField(max_length=100)              # e.g. "Semester 1 – 2026/27"
    code       = models.CharField(max_length=20, unique=True)  # e.g. "2026-S1"
    start_date = models.DateField()
    end_date   = models.DateField()
    reg_start  = models.DateTimeField(help_text='Registration window opens')
    reg_end    = models.DateTimeField(help_text='Registration window closes')
    status     = models.CharField(max_length=20, choices=Status.choices, default=Status.UPCOMING)

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return self.name

    @property
    def is_registration_open(self):
        now = timezone.now()
        return self.reg_start <= now <= self.reg_end


class Course(models.Model):
    code         = models.CharField(max_length=20, unique=True)
    title        = models.CharField(max_length=200)
    description  = models.TextField(blank=True)
    credit_hours = models.PositiveSmallIntegerField(default=3)
    department   = models.ForeignKey(
        'students.Department', on_delete=models.PROTECT, related_name='courses'
    )
    is_active    = models.BooleanField(default=True)

    # Prerequisites: other courses that must be completed before this one
    prerequisites = models.ManyToManyField(
        'self', symmetrical=False, blank=True, related_name='prerequisite_for'
    )
    # Co-requisites: courses that must be taken simultaneously
    corequisites  = models.ManyToManyField(
        'self', symmetrical=False, blank=True, related_name='corequisite_for'
    )

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f'{self.code} – {self.title}'


class Classroom(models.Model):
    name     = models.CharField(max_length=100)
    building = models.CharField(max_length=100, blank=True)
    capacity = models.PositiveSmallIntegerField(default=40)

    def __str__(self):
        return f'{self.building} {self.name} (cap: {self.capacity})'


class Section(models.Model):
    """A specific offering of a Course in a Term with schedule, instructor, room."""
    class DayOfWeek(models.IntegerChoices):
        MONDAY    = 1, 'Monday'
        TUESDAY   = 2, 'Tuesday'
        WEDNESDAY = 3, 'Wednesday'
        THURSDAY  = 4, 'Thursday'
        FRIDAY    = 5, 'Friday'
        SATURDAY  = 6, 'Saturday'

    course       = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='sections')
    term         = models.ForeignKey(Term, on_delete=models.PROTECT, related_name='sections')
    section_code = models.CharField(max_length=10)           # e.g. "A", "B", "01"
    instructor   = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='teaching_sections',
        limit_choices_to={'role': 'instructor'}
    )
    classroom    = models.ForeignKey(Classroom, on_delete=models.SET_NULL, null=True, blank=True)
    max_capacity = models.PositiveSmallIntegerField(default=40)
    # Schedule
    day_of_week  = models.IntegerField(choices=DayOfWeek.choices)
    start_time   = models.TimeField()
    end_time     = models.TimeField()
    # Registration window overrides (optional, falls back to Term dates)
    reg_start    = models.DateTimeField(null=True, blank=True)
    reg_end      = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('course', 'term', 'section_code')
        ordering = ['term', 'course', 'section_code']

    def __str__(self):
        return f'{self.course.code}-{self.section_code} ({self.term.code})'

    @property
    def enrolled_count(self):
        return self.enrollments.filter(status='enrolled').count()

    @property
    def waitlist_count(self):
        return self.enrollments.filter(status='waitlisted').count()

    @property
    def is_full(self):
        return self.enrolled_count >= self.max_capacity

    @property
    def available_seats(self):
        return max(0, self.max_capacity - self.enrolled_count)

    @property
    def effective_reg_start(self):
        return self.reg_start or self.term.reg_start

    @property
    def effective_reg_end(self):
        return self.reg_end or self.term.reg_end

    @property
    def is_registration_open(self):
        now = timezone.now()
        return self.effective_reg_start <= now <= self.effective_reg_end
