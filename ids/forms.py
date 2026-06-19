from django import forms
from .models import StudentID, StaffID

class StudentIDForm(forms.ModelForm):
    class Meta:
        model = StudentID
        exclude = ('uid', 'qr_code', 'issue_date')

class StaffIDForm(forms.ModelForm):
    class Meta:
        model = StaffID
        exclude = ('uid', 'qr_code', 'issue_date')
