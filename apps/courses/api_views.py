from rest_framework import generics, filters
from rest_framework.permissions import IsAuthenticated
from apps.accounts.permissions import IsAdminOrRegistrar
from .models import Course, Term, Section, Classroom
from .serializers import CourseSerializer, TermSerializer, SectionSerializer, ClassroomSerializer


class TermListAPIView(generics.ListCreateAPIView):
    queryset = Term.objects.all()
    serializer_class = TermSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminOrRegistrar()]
        return [IsAuthenticated()]


class TermDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Term.objects.all()
    serializer_class = TermSerializer
    permission_classes = [IsAdminOrRegistrar]


class CourseListAPIView(generics.ListCreateAPIView):
    queryset = Course.objects.filter(is_active=True).select_related('department')
    serializer_class = CourseSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['code', 'title', 'department__name']

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminOrRegistrar()]
        return [IsAuthenticated()]


class CourseDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsAdminOrRegistrar]


class SectionListAPIView(generics.ListCreateAPIView):
    queryset = Section.objects.select_related('course', 'term', 'instructor', 'classroom')
    serializer_class = SectionSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['course__code', 'course__title', 'term__name']

    def get_queryset(self):
        qs = super().get_queryset()
        term = self.request.query_params.get('term')
        if term:
            qs = qs.filter(term_id=term)
        return qs

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAdminOrRegistrar()]
        return [IsAuthenticated()]


class SectionDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Section.objects.all()
    serializer_class = SectionSerializer
    permission_classes = [IsAdminOrRegistrar]


class ClassroomListAPIView(generics.ListCreateAPIView):
    queryset = Classroom.objects.all()
    serializer_class = ClassroomSerializer
    permission_classes = [IsAdminOrRegistrar]
