"""
RBAC Permission Classes for DRF views.
"""
from rest_framework.permissions import BasePermission
from apps.accounts.models import User


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.Role.ADMIN


class IsRegistrar(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            User.Role.REGISTRAR, User.Role.ADMIN
        )


class IsInstructor(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.Role.INSTRUCTOR


class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == User.Role.STUDENT


class IsAdminOrRegistrar(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in (
            User.Role.ADMIN, User.Role.REGISTRAR
        )


class IsOwnerOrAdmin(BasePermission):
    """Object-level: allow the resource owner or any admin."""
    def has_object_permission(self, request, view, obj):
        if request.user.role in (User.Role.ADMIN, User.Role.REGISTRAR):
            return True
        # obj must have a user or student.user attr
        owner = getattr(obj, 'user', None) or getattr(
            getattr(obj, 'student', None), 'user', None
        )
        return owner == request.user
