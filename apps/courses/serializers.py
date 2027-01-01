from rest_framework import serializers
from .models import Course, Term, Section, Classroom


class ClassroomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classroom
        fields = '__all__'


class TermSerializer(serializers.ModelSerializer):
    is_registration_open = serializers.BooleanField(read_only=True)

    class Meta:
        model = Term
        fields = '__all__'


class CourseSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    prerequisites   = serializers.PrimaryKeyRelatedField(many=True, queryset=Course.objects.all())
    corequisites    = serializers.PrimaryKeyRelatedField(many=True, queryset=Course.objects.all())

    class Meta:
        model = Course
        fields = '__all__'


class SectionSerializer(serializers.ModelSerializer):
    course_code      = serializers.CharField(source='course.code', read_only=True)
    course_title     = serializers.CharField(source='course.title', read_only=True)
    term_name        = serializers.CharField(source='term.name', read_only=True)
    instructor_name  = serializers.CharField(source='instructor.get_full_name', read_only=True)
    classroom_name   = serializers.CharField(source='classroom.name', read_only=True)
    enrolled_count   = serializers.IntegerField(read_only=True)
    waitlist_count   = serializers.IntegerField(read_only=True)
    available_seats  = serializers.IntegerField(read_only=True)
    is_full          = serializers.BooleanField(read_only=True)
    is_registration_open = serializers.BooleanField(read_only=True)
    day_of_week_display  = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = Section
        fields = '__all__'
