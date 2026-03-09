from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model

User = get_user_model()

class UserProfile(models.Model):
    """Extended user profile to track Google OAuth users"""
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name="User"
    )
    is_google_user = models.BooleanField(
        default=False,
        help_text="True if user signed up via Google OAuth"
    )
    google_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Google user ID"
    )
    google_email = models.EmailField(
        blank=True,
        null=True,
        help_text="Email from Google account"
    )
    google_picture = models.URLField(
        blank=True,
        null=True,
        help_text="Profile picture URL from Google"
    )
    google_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Full name from Google account"
    )
    first_google_login = models.DateTimeField(
        blank=True,
        null=True,
        help_text="When user first logged in with Google"
    )
    last_google_login = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Last time user logged in with Google"
    )
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="User's phone number for checkout"
    )
    address = models.TextField(
        blank=True,
        null=True,
        help_text="User's address for checkout"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"
        ordering = ['-created_at']

    def __str__(self):
        auth_method = "Google" if self.is_google_user else "Email/Password"
        return f"{self.user.username} ({auth_method})"

# Create your models here.

class GoogleOAuthSettings(models.Model):
    """Model to store Google OAuth credentials configured from admin panel"""
    client_id = models.CharField(
        max_length=500,
        help_text="Google OAuth Client ID"
    )
    client_secret = models.CharField(
        max_length=500,
        help_text="Google OAuth Client Secret"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Enable/Disable Google OAuth sign-in"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Google OAuth Settings"
        verbose_name_plural = "Google OAuth Settings"
        ordering = ['-updated_at']

    def __str__(self):
        return f"Google OAuth Settings (Active: {self.is_active})"

    def clean(self):
        # Ensure only one active setting exists
        if self.is_active:
            existing = GoogleOAuthSettings.objects.filter(is_active=True).exclude(pk=self.pk)
            if existing.exists():
                raise ValidationError("Only one Google OAuth setting can be active at a time.")

    def save(self, *args, **kwargs):
        self.full_clean()
        # If this is being set as active, deactivate others
        if self.is_active:
            GoogleOAuthSettings.objects.filter(is_active=True).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)

    @classmethod
    def get_active_settings(cls):
        """Get the active Google OAuth settings"""
        return cls.objects.filter(is_active=True).first()
