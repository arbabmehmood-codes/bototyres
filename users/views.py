from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .forms import EmailSignupForm, EmailLoginForm
from django.contrib import messages
from django.conf import settings
from django.urls import reverse
from django.http import HttpResponseBadRequest
from django.utils import timezone
from .models import GoogleOAuthSettings, UserProfile
from cart.utils import migrate_session_cart_to_user
import requests
import secrets
import json
from urllib.parse import urlencode

User = get_user_model()

def index(request):
    return render(request, 'users/index.html')

def login_view(request):
    if request.method == 'POST':
        form = EmailLoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            # Staff and superusers must use admin panel login, not customer login
            if user.is_superuser or user.is_staff:
                messages.error(request, 'Admin accounts cannot log in here. Please use the admin panel.')
                return redirect('users:login')
            login(request, user)
            # Migrate session cart to user's database cart
            migrate_session_cart_to_user(request, user)
            return redirect('home:index')
    else:
        form = EmailLoginForm()
    
    # Get Google OAuth settings for template
    google_oauth = GoogleOAuthSettings.get_active_settings()
    return render(request, 'users/login.html', {
        'form': form,
        'google_oauth': google_oauth
    })

def signup_view(request):
    if request.method == 'POST':
        form = EmailSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home:index')
    else:
        form = EmailSignupForm()
    
    # Get Google OAuth settings for template
    google_oauth = GoogleOAuthSettings.get_active_settings()
    return render(request, 'users/signup.html', {
        'form': form,
        'google_oauth': google_oauth
    })

def logout_view(request):
    logout(request)
    return redirect('home:index')

def google_login(request):
    """Initiate Google OAuth login"""
    oauth_settings = GoogleOAuthSettings.get_active_settings()
    
    if not oauth_settings:
        return HttpResponseBadRequest("Google OAuth is not configured. Please contact administrator.")
    
    # Generate state token for CSRF protection
    state = secrets.token_urlsafe(32)
    request.session['google_oauth_state'] = state
    
    # Build Google OAuth URL
    redirect_uri = request.build_absolute_uri(reverse('users:google_callback'))
    scope = 'openid email profile'
    
    # Build query parameters with proper URL encoding
    params = {
        'client_id': oauth_settings.client_id,
        'redirect_uri': redirect_uri,
        'response_type': 'code',
        'scope': scope,
        'state': state,
        'access_type': 'online',
        'prompt': 'select_account'
    }
    
    google_auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
    
    return redirect(google_auth_url)

def google_callback(request):
    """Handle Google OAuth callback"""
    oauth_settings = GoogleOAuthSettings.get_active_settings()
    
    if not oauth_settings:
        return HttpResponseBadRequest("Google OAuth is not configured.")
    
    # Verify state token
    state = request.GET.get('state')
    session_state = request.session.get('google_oauth_state')
    
    if not state or state != session_state:
        return HttpResponseBadRequest("Invalid state parameter. Possible CSRF attack.")
    
    # Remove state from session
    del request.session['google_oauth_state']
    
    # Get authorization code
    code = request.GET.get('code')
    if not code:
        error = request.GET.get('error', 'Unknown error')
        return HttpResponseBadRequest(f"OAuth error: {error}")
    
    # Exchange code for access token
    redirect_uri = request.build_absolute_uri(reverse('users:google_callback'))
    
    token_url = "https://oauth2.googleapis.com/token"
    token_data = {
        'code': code,
        'client_id': oauth_settings.client_id,
        'client_secret': oauth_settings.client_secret,
        'redirect_uri': redirect_uri,
        'grant_type': 'authorization_code',
    }
    
    token_response = requests.post(token_url, data=token_data)
    
    if token_response.status_code != 200:
        return HttpResponseBadRequest("Failed to obtain access token from Google.")
    
    token_json = token_response.json()
    access_token = token_json.get('access_token')
    
    if not access_token:
        return HttpResponseBadRequest("Failed to obtain access token.")
    
    # Get user info from Google
    user_info_url = "https://www.googleapis.com/oauth2/v2/userinfo"
    headers = {'Authorization': f'Bearer {access_token}'}
    user_info_response = requests.get(user_info_url, headers=headers)
    
    if user_info_response.status_code != 200:
        return HttpResponseBadRequest("Failed to get user information from Google.")
    
    user_info = user_info_response.json()
    
    # Extract user information
    google_id = user_info.get('id')
    email = user_info.get('email')
    first_name = user_info.get('given_name', '')
    last_name = user_info.get('family_name', '')
    full_name = user_info.get('name', '')
    picture = user_info.get('picture', '')
    
    if not email:
        return HttpResponseBadRequest("Email not provided by Google.")
    
    # Get or create user (staff/superusers cannot use customer login)
    user_created = False
    try:
        user = User.objects.get(email=email)
        if user.is_superuser or user.is_staff:
            messages.error(request, 'Admin accounts cannot log in here. Please use the admin panel.')
            return redirect('users:login')
    except User.DoesNotExist:
        # Create new user
        user_created = True
        username = email.split('@')[0]
        # Ensure username is unique
        base_username = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1
        
        user = User.objects.create_user(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
        )
        user.is_staff = False
        user.is_superuser = False
        user.save()
    
    # Update or create user profile with Google OAuth information
    profile, profile_created = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'is_google_user': True,
            'google_id': google_id,
            'google_email': email,
            'google_picture': picture,
            'google_name': full_name,
            'first_google_login': timezone.now(),
            'last_google_login': timezone.now(),
        }
    )
    
    # If profile already existed, update it
    if not profile_created:
        profile.is_google_user = True
        profile.google_id = google_id
        profile.google_email = email
        profile.google_picture = picture
        profile.google_name = full_name
        if not profile.first_google_login:
            profile.first_google_login = timezone.now()
        profile.last_google_login = timezone.now()
        profile.save()
    
    # Update user's first_name and last_name if they're empty and we have them from Google
    if not user.first_name and first_name:
        user.first_name = first_name
    if not user.last_name and last_name:
        user.last_name = last_name
    if user.first_name or user.last_name:
        user.save()
    
    # Log the user in
    login(request, user)
    
    # Migrate session cart to user's database cart
    migrate_session_cart_to_user(request, user)
    
    # Redirect to home
    return redirect('home:index')
