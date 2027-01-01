from rest_framework import serializers
from .models import StudentProfile, EmergencyContact, StudentDocument, StudentHold, ProfileChangeRequest, Department, Program


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = '__all__'


class ProgramSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    class Meta:
        model = Program
        fields = '__all__'


class EmergencyContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyContact
        exclude = ('student',)


class StudentDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentDocument
        fields = '__all__'
        read_only_fields = ('uploaded_at', 'reviewed_by', 'reviewed_at')


class StudentHoldSerializer(serializers.ModelSerializer):
    placed_by_name = serializers.CharField(source='placed_by.get_full_name', read_only=True)
    class Meta:
        model = StudentHold
        fields = '__all__'
        read_only_fields = ('placed_at', 'lifted_at')


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name          = serializers.CharField(source='user.get_full_name', read_only=True)
    email              = serializers.CharField(source='user.email', read_only=True)
    program_name       = serializers.CharField(source='program.name', read_only=True)
    department_name    = serializers.CharField(source='department.name', read_only=True)
    has_hold           = serializers.BooleanField(read_only=True)
    emergency_contacts = EmergencyContactSerializer(many=True, read_only=True)
    documents          = StudentDocumentSerializer(many=True, read_only=True)
    holds              = StudentHoldSerializer(many=True, read_only=True)

    class Meta:
        model = StudentProfile
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class ProfileChangeRequestSerializer(serializers.ModelSerializer):
    student_id = serializers.CharField(source='student.student_id', read_only=True)
    class Meta:
        model = ProfileChangeRequest
        fields = '__all__'
        read_only_fields = ('requested_at', 'reviewed_at', 'reviewed_by')
