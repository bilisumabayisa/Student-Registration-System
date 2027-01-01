"""
Student Profile Models – Demographics, Emergency Contacts, Documents, Hold Status
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


def student_document_path(instance, filename):
    return f'students/{instance.student.student_id}/documents/{filename}'


class Department(models.Model):
    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=10, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.code} – {self.name}'


class Program(models.Model):
    name       = models.CharField(max_length=150)
    code       = models.CharField(max_length=20, unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT, related_name='programs')
    duration_years = models.PositiveSmallIntegerField(default=4)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.code} – {self.name}'


class StudentProfile(models.Model):
    class Gender(models.TextChoices):
        MALE   = 'M', 'Male'
        FEMALE = 'F', 'Female'
        OTHER  = 'O', 'Other'

    class EnrollmentStatus(models.TextChoices):
        ACTIVE     = 'active',     'Active'
        INACTIVE   = 'inactive',   'Inactive'
        GRADUATED  = 'graduated',  'Graduated'
        SUSPENDED  = 'suspended',  'Suspended'
        WITHDRAWN  = 'withdrawn',  'Withdrawn'

    class Level(models.TextChoices):
        YEAR_1 = '1', 'Year 1'
        YEAR_2 = '2', 'Year 2'
        YEAR_3 = '3', 'Year 3'
        YEAR_4 = '4', 'Year 4'
        YEAR_5 = '5', 'Year 5'
        POSTGRAD = 'PG', 'Postgraduate'

    user       = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    student_id = models.CharField(max_length=20, unique=True)
    program    = models.ForeignKey(Program, on_delete=models.SET_NULL, null=True, related_name='students')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='students')
    level      = models.CharField(max_length=5, choices=Level.choices, default=Level.YEAR_1)
    enrollment_status = models.CharField(max_length=20, choices=EnrollmentStatus.choices, default=EnrollmentStatus.ACTIVE)

    # Demographics
    date_of_birth = models.DateField(null=True, blank=True)
    gender        = models.CharField(max_length=1, choices=Gender.choices, blank=True)
    nationality   = models.CharField(max_length=100, blank=True)
    national_id   = models.CharField(max_length=50, blank=True)

    # Contact
    phone_number    = models.CharField(max_length=20, blank=True)
    address         = models.TextField(blank=True)
    city            = models.CharField(max_length=100, blank=True)
    country         = models.CharField(max_length=100, default='Ethiopia')

    # Timestamps
    admission_date  = models.DateField(default=timezone.now)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['student_id']

    def __str__(self):
        return f'{self.student_id} – {self.user.get_full_name()}'

    @property
    def has_hold(self):
        return self.holds.filter(is_active=True).exists()

    @property
    def active_holds(self):
        return self.holds.filter(is_active=True)


class EmergencyContact(models.Model):
    student      = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='emergency_contacts')
    full_name    = models.CharField(max_length=150)
    relationship = models.CharField(max_length=80)
    phone        = models.CharField(max_length=20)
    email        = models.EmailField(blank=True)
    address      = models.TextField(blank=True)

    def __str__(self):
        return f'{self.full_name} ({self.relationship}) – {self.student.student_id}'


class StudentDocument(models.Model):
    class DocType(models.TextChoices):
        NATIONAL_ID       = 'national_id',       'National ID'
        TRANSCRIPT        = 'transcript',        'Academic Transcript'
        ADMISSION_LETTER  = 'admission_letter',  'Admission Letter'
        PHOTO             = 'photo',             'Photo'
        OTHER             = 'other',             'Other'

    class Status(models.TextChoices):
        PENDING  = 'pending',  'Pending Review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    student     = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='documents')
    doc_type    = models.CharField(max_length=30, choices=DocType.choices)
    file        = models.FileField(upload_to=student_document_path)
    description = models.CharField(max_length=255, blank=True)
    status      = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_documents'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes       = models.TextField(blank=True)

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f'{self.student.student_id} – {self.get_doc_type_display()}'


class StudentHold(models.Model):
    class HoldType(models.TextChoices):
        FINANCIAL      = 'financial',      'Financial Hold'
        ADMINISTRATIVE = 'administrative', 'Administrative Hold'
        ACADEMIC       = 'academic',       'Academic Hold'
        LIBRARY        = 'library',        'Library Hold'

    student    = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='holds')
    hold_type  = models.CharField(max_length=30, choices=HoldType.choices)
    reason     = models.TextField()
    is_active  = models.BooleanField(default=True)
    placed_by  = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name='placed_holds'
    )
    placed_at  = models.DateTimeField(auto_now_add=True)
    lifted_by  = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='lifted_holds'
    )
    lifted_at  = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-placed_at']

    def __str__(self):
        return f'{self.get_hold_type_display()} – {self.student.student_id}'


class ProfileChangeRequest(models.Model):
    """Admin-approval required for critical identity field changes."""
    class Status(models.TextChoices):
        PENDING  = 'pending',  'Pending'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    student        = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='change_requests')
    field_name     = models.CharField(max_length=100)
    current_value  = models.TextField()
    requested_value = models.TextField()
    justification  = models.TextField()
    status         = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    requested_at   = models.DateTimeField(auto_now_add=True)
    reviewed_by    = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='profile_reviews'
    )
    reviewed_at    = models.DateTimeField(null=True, blank=True)
    admin_notes    = models.TextField(blank=True)

    class Meta:
        ordering = ['-requested_at']

    def __str__(self):
        return f'{self.student.student_id} – Change: {self.field_name} ({self.status})'
