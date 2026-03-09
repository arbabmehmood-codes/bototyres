from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password

User = get_user_model()


class EmailSignupForm(forms.Form):
    """Signup with email (Gmail), password, and confirm password"""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@gmail.com',
            'autocomplete': 'email',
        }),
        label='Email',
        help_text='Use your Gmail or any email address',
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        }),
        label='Password',
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'autocomplete': 'new-password',
        }),
        label='Confirm Password',
    )

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Passwords do not match.')
        if password2:
            validate_password(password2, User(username='temp', email=self.cleaned_data.get('email', '')))
        return password2

    def save(self):
        email = self.cleaned_data['email']
        password = self.cleaned_data['password1']
        # Generate unique username from email
        username = email.split('@')[0]
        base_username = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )
        user.is_staff = False
        user.is_superuser = False
        user.save()
        return user


class EmailLoginForm(forms.Form):
    """Login with email and password"""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your.email@gmail.com',
            'autocomplete': 'email',
        }),
        label='Email',
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your password',
            'autocomplete': 'current-password',
        }),
        label='Password',
    )

    def clean(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        password = self.cleaned_data.get('password')
        if not email or not password:
            return self.cleaned_data
        try:
            user = User.objects.get(email=email)
            if authenticate(username=user.username, password=password):
                self.cleaned_data['user'] = user
                return self.cleaned_data
        except User.DoesNotExist:
            pass
        raise forms.ValidationError('Invalid email or password.')
