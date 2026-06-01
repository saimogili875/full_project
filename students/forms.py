from django import forms
from .models import Student


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['admission_number', 'hall_ticket_number', 'name', 'father_name',
                  'mother_name', 'mobile', 'aadhaar', 'address', 'section',
                  'academic_year', 'photo']
        widgets = {
            f: forms.TextInput(attrs={'class': 'form-control'})
            for f in ['admission_number', 'hall_ticket_number', 'name',
                      'father_name', 'mother_name', 'mobile', 'aadhaar']
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['address'].widget = forms.Textarea(attrs={'class': 'form-control', 'rows': 2})
        self.fields['section'].widget.attrs['class'] = 'form-select'
        self.fields['academic_year'].widget.attrs['class'] = 'form-select'
        self.fields['photo'].widget.attrs['class'] = 'form-control'


class StudentSearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'placeholder': 'Search by name, admission no, mobile, aadhaar...'
    }))
