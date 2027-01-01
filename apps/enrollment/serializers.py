from rest_framework import serializers
from .models import Enrollment, RegistrationCart, CartItem


class CartItemSerializer(serializers.ModelSerializer):
    course_code  = serializers.CharField(source='section.course.code', read_only=True)
    course_title = serializers.CharField(source='section.course.title', read_only=True)
    section_code = serializers.CharField(source='section.section_code', read_only=True)
    day          = serializers.CharField(source='section.get_day_of_week_display', read_only=True)
    start_time   = serializers.TimeField(source='section.start_time', read_only=True)
    end_time     = serializers.TimeField(source='section.end_time', read_only=True)

    class Meta:
        model  = CartItem
        fields = '__all__'


class EnrollmentSerializer(serializers.ModelSerializer):
    student_id   = serializers.CharField(source='student.student_id', read_only=True)
    student_name = serializers.CharField(source='student.user.get_full_name', read_only=True)
    course_code  = serializers.CharField(source='section.course.code', read_only=True)
    course_title = serializers.CharField(source='section.course.title', read_only=True)
    section_code = serializers.CharField(source='section.section_code', read_only=True)
    term_name    = serializers.CharField(source='section.term.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model  = Enrollment
        fields = '__all__'
        read_only_fields = ('enrolled_at', 'updated_at', 'waitlist_position')
