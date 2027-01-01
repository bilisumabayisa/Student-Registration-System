"""
Accounts Models – Custom User, MFA, Password Reset Tokens, and Audit Helpers
"""
import secrets
import string
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email address is required.')
        email = self.normalize_email(email)
        extra_fields.setdefault('is_active', True)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', User.Role.ADMIN)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Central user model supporting RBAC via the Role field.
    Roles: STUDENT | ADMIN | REGISTRAR | INSTRUCTOR
    """
    class Role(models.TextChoices):
        STUDENT    = 'student',    _('Student')
        ADMIN      = 'admin',      _('Administrator')
        REGISTRAR  = 'registrar',  _('Registrar Staff')
        INSTRUCTOR = 'instructor', _('Instructor')

    email      = models.EmailField(_('email address'), unique=True)
    username   = models.CharField(max_length=50, unique=True)
    first_name = models.CharField(max_length=100)
    last_name  = models.CharField(max_length=100)
    role       = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)

    # Flags
    is_active  = models.BooleanField(default=True)
    is_staff   = models.BooleanField(default=False)

    # MFA
    mfa_enabled = models.BooleanField(default=False)
    mfa_secret  = models.CharField(max_length=64, blank=True)

    # Timestamps
    date_joined   = models.DateTimeField(default=timezone.now)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)
    last_activity = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.get_full_name()} <{self.email}>'

    def get_full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_admin(self):
        return self.role == self.Role.ADMIN

    @property
    def is_registrar(self):
        return self.role == self.Role.REGISTRAR

    @property
    def is_instructor(self):
        return self.role == self.Role.INSTRUCTOR


class PasswordResetToken(models.Model):
    """Single-use token for password recovery."""
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reset_tokens')
    token      = models.CharField(max_length=128, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    used       = models.BooleanField(default=False)
    expires_at = models.DateTimeField()

    class Meta:
        verbose_name = 'Password Reset Token'

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = secrets.token_urlsafe(64)
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(hours=2)
        super().save(*args, **kwargs)

    def is_valid(self):
        return not self.used and timezone.now() < self.expires_at

    def __str__(self):
        return f'ResetToken({self.user.email}, expires={self.expires_at})'


class MFACode(models.Model):
    """Time-limited 6-digit OTP for email-based MFA."""
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mfa_codes')
    code       = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    verified   = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'MFA Code'

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = ''.join(secrets.choice(string.digits) for _ in range(6))
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(minutes=10)
        super().save(*args, **kwargs)

    def is_valid(self):
        return not self.verified and timezone.now() < self.expires_at

    def __str__(self):
        return f'MFACode({self.user.email})'
