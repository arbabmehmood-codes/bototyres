from django import forms
from .models import JobApplication, CVSubmission


class JobApplicationForm(forms.ModelForm):
    """Form for job applications"""
    
    class Meta:
        model = JobApplication
        fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'cover_letter', 'cv']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'First Name',
                'required': True,
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Last Name',
                'required': True,
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your.email@example.com',
                'required': True,
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone Number',
                'required': True,
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Address (Optional)',
                'rows': 3,
            }),
            'cover_letter': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Tell us why you are interested in this position...',
                'rows': 6,
                'required': True,
            }),
            'cv': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx',
                'required': True,
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].label = 'First Name'
        self.fields['last_name'].label = 'Last Name'
        self.fields['email'].label = 'Email Address'
        self.fields['phone'].label = 'Phone Number'
        self.fields['address'].label = 'Address'
        self.fields['cover_letter'].label = 'Cover Letter'
        self.fields['cv'].label = 'Upload CV'
    
    def clean_cv(self):
        cv = self.cleaned_data.get('cv')
        if cv:
            # Check file size (5MB limit)
            if cv.size > 5 * 1024 * 1024:
                raise forms.ValidationError("CV file size should not exceed 5MB.")
            # Check file extension
            if not cv.name.lower().endswith(('.pdf', '.doc', '.docx')):
                raise forms.ValidationError("Please upload a PDF or Word document.")
        return cv


class CVSubmissionForm(forms.ModelForm):
    """Form for general CV submissions"""
    
    class Meta:
        model = CVSubmission
        fields = ['first_name', 'last_name', 'email', 'phone', 'address', 'department', 'cv']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'cv-form-control',
                'placeholder': 'First Name',
                'required': True,
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'cv-form-control',
                'placeholder': 'Last Name',
                'required': True,
            }),
            'email': forms.EmailInput(attrs={
                'class': 'cv-form-control',
                'placeholder': 'your.email@example.com',
                'required': True,
            }),
            'phone': forms.TextInput(attrs={
                'class': 'cv-form-control',
                'placeholder': 'Phone Number',
                'required': True,
            }),
            'address': forms.Textarea(attrs={
                'class': 'cv-form-control',
                'placeholder': 'Address (Optional)',
                'rows': 3,
            }),
            'department': forms.TextInput(attrs={
                'class': 'cv-form-control',
                'placeholder': 'Department of Interest',
                'required': True,
            }),
            'cv': forms.FileInput(attrs={
                'class': 'cv-form-control',
                'accept': '.pdf,.doc,.docx',
                'required': True,
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].label = 'First Name'
        self.fields['last_name'].label = 'Last Name'
        self.fields['email'].label = 'Email Address'
        self.fields['phone'].label = 'Phone Number'
        self.fields['address'].label = 'Address'
        self.fields['department'].label = 'Department'
        self.fields['cv'].label = 'Upload CV'
    
    def clean_cv(self):
        cv = self.cleaned_data.get('cv')
        if cv:
            # Check file size (5MB limit)
            if cv.size > 5 * 1024 * 1024:
                raise forms.ValidationError("CV file size should not exceed 5MB.")
            # Check file extension
            if not cv.name.lower().endswith(('.pdf', '.doc', '.docx')):
                raise forms.ValidationError("Please upload a PDF or Word document.")
        return cv

