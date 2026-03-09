from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from django.utils.html import format_html
from .models import GoogleOAuthSettings, UserProfile

User = get_user_model()

@admin.register(GoogleOAuthSettings)
class GoogleOAuthSettingsAdmin(admin.ModelAdmin):
    list_display = ('is_active', 'client_id', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at', 'updated_at')
    fields = ('client_id', 'client_secret', 'is_active', 'redirect_uri_info')
    readonly_fields = ('created_at', 'updated_at', 'redirect_uri_info')
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # editing an existing object
            return self.readonly_fields + ('created_at', 'updated_at')
        return self.readonly_fields
    
    def redirect_uri_info(self, obj):
        """Display the redirect URI that needs to be configured in Google Cloud Console"""
        return format_html(
            '<div style="background-color: #f0f0f0; padding: 15px; border-radius: 4px; margin-top: 10px; border-left: 4px solid #4285f4;">'
            '<strong style="color: #333;">⚠️ Important: Add these Redirect URIs in Google Cloud Console</strong><br><br>'
            '<strong>For local development, add these URIs:</strong><br>'
            '<code style="background-color: #fff; padding: 8px; display: block; margin: 5px 0; border-radius: 3px; font-size: 12px;">http://127.0.0.1:8000/users/google/callback/</code>'
            '<code style="background-color: #fff; padding: 8px; display: block; margin: 5px 0; border-radius: 3px; font-size: 12px;">http://localhost:8000/users/google/callback/</code><br>'
            '<strong>For production, add your domain:</strong><br>'
            '<code style="background-color: #fff; padding: 8px; display: block; margin: 5px 0; border-radius: 3px; font-size: 12px;">https://yourdomain.com/users/google/callback/</code><br>'
            '<hr style="margin: 10px 0; border: none; border-top: 1px solid #ddd;">'
            '<small style="color: #666;">'
            '📝 Steps: Go to <a href="https://console.cloud.google.com/apis/credentials" target="_blank" style="color: #4285f4;">Google Cloud Console → APIs & Services → Credentials</a><br>'
            '→ Click on your OAuth 2.0 Client ID → Add URI to "Authorized redirect URIs" → Save'
            '</small>'
            '</div>'
        )
    
    redirect_uri_info.short_description = "Google OAuth Redirect URI Configuration"


class UserProfileInline(admin.StackedInline):
    """Inline admin for UserProfile"""
    model = UserProfile
    can_delete = False
    verbose_name_plural = "Google OAuth Information"
    fields = (
        'is_google_user',
        'google_id',
        'google_email',
        'google_name',
        'google_picture_display',
        'first_google_login',
        'last_google_login',
    )
    readonly_fields = (
        'is_google_user',
        'google_id',
        'google_email',
        'google_name',
        'google_picture_display',
        'first_google_login',
        'last_google_login',
    )
    
    def has_add_permission(self, request, obj=None):
        return False
    
    def google_picture_display(self, obj):
        """Display Google profile picture"""
        if obj and obj.google_picture:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; border-radius: 50%; border: 2px solid #ddd;" />',
                obj.google_picture
            )
        return "No picture available"
    
    google_picture_display.short_description = "Profile Picture"


# Unregister default User admin if it exists
if admin.site.is_registered(User):
    admin.site.unregister(User)

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User Admin with Google OAuth information"""
    inlines = (UserProfileInline,)
    
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_google_user_display',
        'is_staff',
        'is_active',
        'date_joined',
    )
    
    list_filter = (
        'is_staff',
        'is_superuser',
        'is_active',
        'date_joined',
    ) + BaseUserAdmin.list_filter
    
    def is_google_user_display(self, obj):
        """Display if user is a Google OAuth user"""
        try:
            profile = obj.profile
            if profile.is_google_user:
                return format_html(
                    '<span style="color: #4285f4; font-weight: bold;">✓ Google User</span>'
                )
        except UserProfile.DoesNotExist:
            pass
        return format_html('<span style="color: #999;">Regular User</span>')
    
    is_google_user_display.short_description = "Auth Method"
    is_google_user_display.admin_order_field = 'profile__is_google_user'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Admin for UserProfile model"""
    list_display = (
        'user',
        'is_google_user',
        'google_email',
        'google_name',
        'first_google_login',
        'last_google_login',
    )
    
    list_filter = (
        'is_google_user',
        'first_google_login',
        'last_google_login',
        'created_at',
    )
    
    search_fields = (
        'user__username',
        'user__email',
        'google_email',
        'google_name',
        'google_id',
    )
    
    readonly_fields = (
        'user',
        'google_id',
        'google_email',
        'google_name',
        'google_picture_display',
        'google_picture',
        'first_google_login',
        'last_google_login',
        'created_at',
        'updated_at',
    )
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'is_google_user')
        }),
        ('Google OAuth Information', {
            'fields': (
                'google_id',
                'google_email',
                'google_name',
                'google_picture_display',
                'google_picture',
            ),
            'classes': ('collapse',)
        }),
        ('Login History', {
            'fields': (
                'first_google_login',
                'last_google_login',
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        return False  # Profiles are created automatically
    
    def google_picture_display(self, obj):
        """Display Google profile picture"""
        if obj.google_picture:
            return format_html(
                '<img src="{}" style="width: 50px; height: 50px; border-radius: 50%;" />',
                obj.google_picture
            )
        return "No picture"
    
    google_picture_display.short_description = "Profile Picture"
