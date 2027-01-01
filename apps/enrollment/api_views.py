from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from apps.accounts.permissions import IsAdminOrRegistrar
from apps.courses.models import Section
from apps.students.models import StudentProfile
from .models import Enrollment, CartItem, RegistrationCart
from .serializers import EnrollmentSerializer, CartItemSerializer
from .services import EnrollmentService, RegistrationError


class MyEnrollmentsAPIView(generics.ListAPIView):
    serializer_class   = EnrollmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        profile = get_object_or_404(StudentProfile, user=self.request.user)
        return Enrollment.objects.filter(
            student=profile
        ).select_related('section__course', 'section__term')


class AllEnrollmentsAPIView(generics.ListAPIView):
    serializer_class   = EnrollmentSerializer
    permission_classes = [IsAdminOrRegistrar]

    def get_queryset(self):
        qs = Enrollment.objects.select_related(
            'student__user', 'section__course', 'section__term'
        )
        term = self.request.query_params.get('term')
        stat = self.request.query_params.get('status')
        if term:
            qs = qs.filter(section__term_id=term)
        if stat:
            qs = qs.filter(status=stat)
        return qs


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def enroll_api(request):
    """Single-section enrollment via API."""
    section_id = request.data.get('section_id')
    if not section_id:
        return Response({'detail': 'section_id required.'}, status=status.HTTP_400_BAD_REQUEST)
    profile = get_object_or_404(StudentProfile, user=request.user)
    section = get_object_or_404(Section, pk=section_id)
    try:
        enr = EnrollmentService.enroll_student(profile, section)
        return Response(EnrollmentSerializer(enr).data, status=status.HTTP_201_CREATED)
    except RegistrationError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_cart_api(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    try:
        results = EnrollmentService.submit_cart(profile)
        return Response([
            {
                'section': r['section'].course.code,
                'status': r['enrollment'].status if r['enrollment'] else None,
                'error': r['error'],
            }
            for r in results
        ])
    except RegistrationError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def drop_api(request, enrollment_id):
    profile    = get_object_or_404(StudentProfile, user=request.user)
    enrollment = get_object_or_404(Enrollment, pk=enrollment_id, student=profile)
    try:
        EnrollmentService.drop_enrollment(enrollment, actor=request.user)
        return Response({'detail': 'Dropped successfully.'})
    except RegistrationError as e:
        return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def class_roster_api(request, section_id):
    section = get_object_or_404(Section, pk=section_id)
    enrollments = Enrollment.objects.filter(
        section=section, status=Enrollment.Status.ENROLLED
    ).select_related('student__user')
    return Response(EnrollmentSerializer(enrollments, many=True).data)
