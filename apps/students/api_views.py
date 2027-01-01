from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.accounts.permissions import IsAdminOrRegistrar, IsOwnerOrAdmin
from .models import StudentProfile, EmergencyContact, StudentDocument, StudentHold, ProfileChangeRequest, Department, Program
from .serializers import (
    StudentProfileSerializer, EmergencyContactSerializer, StudentDocumentSerializer,
    StudentHoldSerializer, ProfileChangeRequestSerializer, DepartmentSerializer, ProgramSerializer
)


class DepartmentListAPIView(generics.ListCreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]


class ProgramListAPIView(generics.ListCreateAPIView):
    queryset = Program.objects.select_related('department').all()
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated]


class StudentProfileListAPIView(generics.ListAPIView):
    queryset = StudentProfile.objects.select_related('user', 'program', 'department').all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsAdminOrRegistrar]

    def get_queryset(self):
        qs = super().get_queryset()
        q    = self.request.query_params.get('q')
        dept = self.request.query_params.get('dept')
        stat = self.request.query_params.get('status')
        if q:
            from django.db.models import Q
            qs = qs.filter(
                Q(student_id__icontains=q) | Q(user__first_name__icontains=q) |
                Q(user__last_name__icontains=q) | Q(user__email__icontains=q)
            )
        if dept:
            qs = qs.filter(department__code=dept)
        if stat:
            qs = qs.filter(enrollment_status=stat)
        return qs


class StudentProfileDetailAPIView(generics.RetrieveUpdateAPIView):
    queryset = StudentProfile.objects.all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsOwnerOrAdmin]
    lookup_field = 'student_id'


class DocumentUploadAPIView(generics.ListCreateAPIView):
    serializer_class = StudentDocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return StudentDocument.objects.filter(student__user=self.request.user)

    def perform_create(self, serializer):
        profile = get_object_or_404(StudentProfile, user=self.request.user)
        serializer.save(student=profile)


@api_view(['PATCH'])
@permission_classes([IsAdminOrRegistrar])
def review_document_api(request, pk):
    doc = get_object_or_404(StudentDocument, pk=pk)
    doc.status      = request.data.get('status', doc.status)
    doc.notes       = request.data.get('notes', doc.notes)
    doc.reviewed_by = request.user
    doc.reviewed_at = timezone.now()
    doc.save()
    return Response(StudentDocumentSerializer(doc).data)


class HoldListAPIView(generics.ListCreateAPIView):
    serializer_class = StudentHoldSerializer
    permission_classes = [IsAdminOrRegistrar]

    def get_queryset(self):
        student_id = self.kwargs.get('student_id')
        return StudentHold.objects.filter(student__student_id=student_id)

    def perform_create(self, serializer):
        student = get_object_or_404(StudentProfile, student_id=self.kwargs['student_id'])
        serializer.save(student=student, placed_by=self.request.user)


@api_view(['PATCH'])
@permission_classes([IsAdminOrRegistrar])
def lift_hold_api(request, pk):
    hold = get_object_or_404(StudentHold, pk=pk)
    hold.is_active = False
    hold.lifted_by = request.user
    hold.lifted_at = timezone.now()
    hold.save()
    return Response(StudentHoldSerializer(hold).data)


class ProfileChangeRequestListAPIView(generics.ListAPIView):
    serializer_class = ProfileChangeRequestSerializer
    permission_classes = [IsAdminOrRegistrar]
    queryset = ProfileChangeRequest.objects.filter(status='pending').select_related('student__user')


@api_view(['PATCH'])
@permission_classes([IsAdminOrRegistrar])
def review_change_request_api(request, pk):
    change_req = get_object_or_404(ProfileChangeRequest, pk=pk)
    action = request.data.get('action')
    if action == 'approve':
        profile = change_req.student
        setattr(profile, change_req.field_name, change_req.requested_value)
        profile.save()
        change_req.status = 'approved'
    else:
        change_req.status = 'rejected'
    change_req.admin_notes = request.data.get('notes', '')
    change_req.reviewed_by = request.user
    change_req.reviewed_at = timezone.now()
    change_req.save()
    return Response(ProfileChangeRequestSerializer(change_req).data)
