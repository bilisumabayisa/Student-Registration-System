from django import forms
from .models import StudentProfile, EmergencyContact, StudentDocument, ProfileChangeRequest

CRITICAL_FIELDS = ('national_id', 'date_of_birth', 'student_id')


class StudentProfileUpdateForm(forms.ModelForm):
    """Non-critical contact & personal details – direct update allowed."""
    class Meta:
        model  = StudentProfile
        fields = ('phone_number', 'address', 'city', 'country', 'gender', 'nationality')
        widgets = {f: forms.TextInput(attrs={'class': 'form-control'}) for f in fields}
        widgets['address'] = forms.Textarea(attrs={'class': 'form-control', 'rows': 3})


class StudentProfileForm(forms.ModelForm):
    """Full profile form for admin use."""
    class Meta:
        model  = StudentProfile
        exclude = ('user', 'created_at', 'updated_at')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class EmergencyContactForm(forms.ModelForm):
    class Meta:
        model  = EmergencyContact
        exclude = ('student',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault('class', 'form-control')


class DocumentUploadForm(forms.ModelForm):
    class Meta:
        model  = StudentDocument
        fields = ('doc_type', 'file', 'description')
        widgets = {
            'doc_type':    forms.Select(attrs={'class': 'form-select'}),
            'description': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ProfileChangeRequestForm(forms.ModelForm):
    class Meta:
        model  = ProfileChangeRequest
        fields = ('field_name', 'current_value', 'requested_value', 'justification')
        widgets = {
            'field_name':       forms.Select(
                choices=[('national_id', 'National ID'), ('date_of_birth', 'Date of Birth'),
                         ('first_name', 'First Name'), ('last_name', 'Last Name')],
                attrs={'class': 'form-select'}
            ),
            'current_value':    forms.TextInput(attrs={'class': 'form-control', 'readonly': True}),
            'requested_value':  forms.TextInput(attrs={'class': 'form-control'}),
            'justification':    forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
