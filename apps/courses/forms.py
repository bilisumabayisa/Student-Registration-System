from django import forms
from .models import Course, Term, Section, Classroom


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ('code', 'title', 'description', 'credit_hours', 'department', 'is_active',
                  'prerequisites', 'corequisites')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.SelectMultiple):
                field.widget.attrs['class'] = 'form-select'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs.update({'class': 'form-control', 'rows': 3})
            else:
                field.widget.attrs['class'] = 'form-control'


class TermForm(forms.ModelForm):
    class Meta:
        model = Term
        fields = ('name', 'code', 'start_date', 'end_date', 'reg_start', 'reg_end', 'status')
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date':   forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'reg_start':  forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'reg_end':    forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'status':     forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                field.widget.attrs['class'] = 'form-control'


class SectionForm(forms.ModelForm):
    class Meta:
        model = Section
        fields = ('course', 'term', 'section_code', 'instructor', 'classroom',
                  'max_capacity', 'day_of_week', 'start_time', 'end_time',
                  'reg_start', 'reg_end')
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time':   forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'reg_start':  forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'reg_end':    forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from apps.accounts.models import User
        self.fields['instructor'].queryset = User.objects.filter(role=User.Role.INSTRUCTOR, is_active=True)
        for name, field in self.fields.items():
            if 'class' not in field.widget.attrs:
                if isinstance(field.widget, forms.Select):
                    field.widget.attrs['class'] = 'form-select'
                else:
                    field.widget.attrs['class'] = 'form-control'

    def clean(self):
        cleaned = super().clean()
        start = cleaned.get('start_time')
        end   = cleaned.get('end_time')
        if start and end and start >= end:
            raise forms.ValidationError('Start time must be before end time.')
        return cleaned


class ClassroomForm(forms.ModelForm):
    class Meta:
        model = Classroom
        fields = ('name', 'building', 'capacity')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
