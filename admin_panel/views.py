import json
import urllib.request
import urllib.parse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta

from products.models import Tyre, Brand, TyreCategory, ServiceZone
from orders.models import Order
from users.models import User
from home.models import NotificationBanner, MainSlider, SliderImage, HotSalesProduct, TyrePattern, ServiceVanImage, CustomerReviewImage
from dealers.models import DealerLocation
from customer_reviews.models import Review
from news_events.models import NewsEvent
from about.models import CEOVision, TeamMember, WelfareAssociation
from services.models import Service
from careers.models import Job, JobApplication, CVSubmission
from contactus.models import Contact, ContactInfo
from base.models import FooterInfo
from history.models import HistoryMilestone
from django.forms import ModelForm
from django import forms
from users.models import GoogleOAuthSettings
from .forms import (
    BrandForm, TyreCategoryForm, TyreForm,
    NotificationBannerForm, MainSliderForm, SliderImageForm, HotSalesProductForm,
    ServiceVanImageForm, TyrePatternForm, CustomerReviewImageForm,
    ServiceZoneForm,
    DealerLocationForm, ReviewForm, ReviewMediaFormSet,
    NewsEventForm, NewsEventMediaFormSet,
    CEOVisionForm, TeamMemberForm, WelfareAssociationForm,
    ServiceForm, ServiceImageFormSet, JobForm, HistoryMilestoneForm,
    ContactInfoForm, FooterInfoForm, GoogleOAuthSettingsForm
)


def is_staff_or_superuser(user):
    """Check if user is staff or superuser"""
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def dashboard(request):
    """Admin dashboard with statistics"""
    # Get statistics
    total_products = Tyre.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()
    
    # Recent orders
    recent_orders = Order.objects.select_related('user').order_by('-created_at')[:10]
    
    # Orders statistics
    pending_orders = Order.objects.filter(status='pending').count()
    completed_orders = Order.objects.filter(status='completed').count()
    
    # Revenue (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_revenue = Order.objects.filter(
        status='completed',
        created_at__gte=thirty_days_ago
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    # Products statistics
    active_products = Tyre.objects.filter(is_active=True).count()
    low_stock_products = Tyre.objects.filter(stock_quantity__lt=10).count()
    
    context = {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_users': total_users,
        'pending_orders': pending_orders,
        'completed_orders': completed_orders,
        'recent_revenue': recent_revenue,
        'active_products': active_products,
        'low_stock_products': low_stock_products,
        'recent_orders': recent_orders,
    }
    return render(request, 'admin_panel/dashboard.html', context)


def admin_login(request):
    """Custom admin login view"""
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('admin_panel:dashboard')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user.is_staff or user.is_superuser:
                login(request, user)
                messages.success(request, f'Welcome, {user.username}!')
                return redirect('admin_panel:dashboard')
            else:
                messages.error(request, 'You do not have admin privileges.')
        else:
            messages.error(request, 'Invalid login credentials.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'admin_panel/login.html', {'form': form})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def admin_logout(request):
    """Admin logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('admin_panel:login')


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_products(request):
    """Manage products"""
    products = Tyre.objects.all().order_by('-created_at')
    brands = Brand.objects.all().order_by('name')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(sku__icontains=search_query) |
            Q(brand__name__icontains=search_query)
        )
    
    context = {
        'products': products,
        'brands': brands,
        'search_query': search_query,
    }
    return render(request, 'admin_panel/products.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_product(request):
    """Add new product"""
    if request.method == 'POST':
        form = TyreForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product added successfully!')
            return redirect('admin_panel:products')
    else:
        form = TyreForm()
    
    return render(request, 'admin_panel/product_form.html', {'form': form, 'title': 'Add Product'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_product(request, pk):
    """Edit product"""
    product = get_object_or_404(Tyre, pk=pk)
    if request.method == 'POST':
        form = TyreForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('admin_panel:products')
    else:
        form = TyreForm(instance=product)
    
    return render(request, 'admin_panel/product_form.html', {'form': form, 'product': product, 'title': 'Edit Product'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_product(request, pk):
    """Delete product"""
    if request.method == 'POST':
        product = get_object_or_404(Tyre, pk=pk)
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" has been deleted successfully.')
        return redirect('admin_panel:products')
    return redirect('admin_panel:products')


# Brand CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_brand(request):
    """Add new brand"""
    if request.method == 'POST':
        form = BrandForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Brand added successfully!')
            return redirect('admin_panel:products')
    else:
        form = BrandForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Brand', 'back_url': 'admin_panel:products'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_brand(request, pk):
    """Edit brand"""
    brand = get_object_or_404(Brand, pk=pk)
    if request.method == 'POST':
        form = BrandForm(request.POST, instance=brand)
        if form.is_valid():
            form.save()
            messages.success(request, 'Brand updated successfully!')
            return redirect('admin_panel:products')
    else:
        form = BrandForm(instance=brand)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Brand', 'back_url': 'admin_panel:products'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_brand(request, pk):
    """Delete brand"""
    if request.method == 'POST':
        brand = get_object_or_404(Brand, pk=pk)
        brand_name = brand.name
        # Check if brand is used by any products
        product_count = Tyre.objects.filter(brand=brand).count()
        if product_count > 0:
            messages.error(request, f'Cannot delete brand "{brand_name}" because it is used by {product_count} product(s).')
        else:
            brand.delete()
            messages.success(request, f'Brand "{brand_name}" has been deleted successfully.')
    return redirect('admin_panel:products')


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_orders(request):
    """Manage orders"""
    orders = Order.objects.select_related('user').order_by('-created_at')
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    return render(request, 'admin_panel/orders.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def order_detail(request, pk):
    """Order detail view with status update"""
    order = get_object_or_404(Order, pk=pk)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        payment_received = request.POST.get('payment_received') == 'on'
        
        valid_statuses = [choice[0] for choice in Order.ORDER_STATUS_CHOICES]
        if new_status in valid_statuses:
            order.status = new_status
            order.payment_received = payment_received
            order.save()
            messages.success(request, f'Order updated successfully.')
            return redirect('admin_panel:order_detail', pk=order.pk)
        else:
            messages.error(request, 'Invalid status selected.')
    
    context = {
        'order': order,
        'status_choices': Order.ORDER_STATUS_CHOICES,
    }
    return render(request, 'admin_panel/order_detail.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_users(request):
    """Manage users"""
    users = User.objects.all().order_by('-date_joined')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    context = {
        'users': users,
        'search_query': search_query,
    }
    return render(request, 'admin_panel/users.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def user_detail(request, pk):
    """User detail view"""
    user = get_object_or_404(User, pk=pk)
    user_orders = Order.objects.filter(user=user).order_by('-created_at')
    
    context = {
        'user': user,
        'user_orders': user_orders,
    }
    return render(request, 'admin_panel/user_detail.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_home_content(request):
    """Manage home page content"""
    notification_banners = NotificationBanner.objects.all().order_by('-created_at')
    main_sliders = MainSlider.objects.all()
    slider_images = SliderImage.objects.all().order_by('order', '-created_at')
    hot_sales = HotSalesProduct.objects.all().order_by('order')
    service_van_images = ServiceVanImage.objects.all().order_by('order', '-created_at')
    tyre_patterns = TyrePattern.objects.all().order_by('order', '-created_at')
    customer_review_images = CustomerReviewImage.objects.all().order_by('order', '-created_at')
    
    context = {
        'notification_banners': notification_banners,
        'main_sliders': main_sliders,
        'slider_images': slider_images,
        'hot_sales': hot_sales,
        'service_van_images': service_van_images,
        'tyre_patterns': tyre_patterns,
        'customer_review_images': customer_review_images,
    }
    return render(request, 'admin_panel/home_content.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_dealers(request):
    """Manage dealers"""
    dealers = DealerLocation.objects.all().order_by('-created_at')
    context = {
        'dealers': dealers,
    }
    return render(request, 'admin_panel/dealers.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_reviews(request):
    """Manage customer reviews"""
    reviews = Review.objects.all().order_by('-created_at')
    context = {
        'reviews': reviews,
    }
    return render(request, 'admin_panel/reviews.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_news_events(request):
    """Manage news and events"""
    news_events = NewsEvent.objects.all().order_by('-created_at')
    
    search_query = request.GET.get('search', '')
    if search_query:
        news_events = news_events.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'news_events': news_events,
        'search_query': search_query,
    }
    return render(request, 'admin_panel/news_events.html', context)


# About Management
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_about(request):
    """Manage about content"""
    ceo_visions = CEOVision.objects.all().order_by('-created_at')
    team_members = TeamMember.objects.all().order_by('order', 'name')
    welfare_associations = WelfareAssociation.objects.all().order_by('order', 'name')
    
    context = {
        'ceo_visions': ceo_visions,
        'team_members': team_members,
        'welfare_associations': welfare_associations,
    }
    return render(request, 'admin_panel/about.html', context)


# Services Management
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_services(request):
    """Manage services"""
    services = Service.objects.all().order_by('order', 'created_at')
    
    search_query = request.GET.get('search', '')
    if search_query:
        services = services.filter(
            Q(title__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'services': services,
        'search_query': search_query,
    }
    return render(request, 'admin_panel/services.html', context)


# Careers Management
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_careers(request):
    """Manage careers"""
    jobs = Job.objects.all().order_by('-created_at')
    applications = JobApplication.objects.all().order_by('-created_at')[:20]
    cv_submissions = CVSubmission.objects.all().order_by('-created_at')[:20]
    
    search_query = request.GET.get('search', '')
    if search_query:
        jobs = jobs.filter(
            Q(title__icontains=search_query) |
            Q(location__icontains=search_query) |
            Q(department__icontains=search_query)
        )
    
    context = {
        'jobs': jobs,
        'applications': applications,
        'cv_submissions': cv_submissions,
        'search_query': search_query,
    }
    return render(request, 'admin_panel/careers.html', context)


# Contact Management
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_contact(request):
    """Manage contact submissions"""
    contacts = Contact.objects.all().order_by('-created_at')
    
    # Filter by read/unread
    filter_status = request.GET.get('status', '')
    if filter_status == 'read':
        contacts = contacts.filter(is_read=True)
    elif filter_status == 'unread':
        contacts = contacts.filter(is_read=False)
    
    search_query = request.GET.get('search', '')
    if search_query:
        contacts = contacts.filter(
            Q(name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(subject__icontains=search_query) |
            Q(message__icontains=search_query)
        )
    
    unread_count = Contact.objects.filter(is_read=False).count()
    
    context = {
        'contacts': contacts,
        'search_query': search_query,
        'filter_status': filter_status,
        'unread_count': unread_count,
    }
    return render(request, 'admin_panel/contact.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def contact_detail(request, pk):
    """Contact detail view"""
    contact = get_object_or_404(Contact, pk=pk)
    
    # Mark as read when viewing
    if not contact.is_read:
        contact.is_read = True
        contact.save()
    
    context = {
        'contact': contact,
    }
    return render(request, 'admin_panel/contact_detail.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_contact(request, pk):
    """Delete contact"""
    if request.method == 'POST':
        contact = get_object_or_404(Contact, pk=pk)
        contact_name = contact.name
        contact.delete()
        messages.success(request, f'Contact from "{contact_name}" has been deleted successfully.')
        return redirect('admin_panel:contact')
    return redirect('admin_panel:contact')


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_contact_info(request):
    """Edit contact page info - address, phone, email, business hours"""
    contact_info = ContactInfo.get_singleton()
    if request.method == 'POST':
        form = ContactInfoForm(request.POST, instance=contact_info)
        if form.is_valid():
            form.save()
            messages.success(request, 'Contact information updated successfully!')
            return redirect('admin_panel:contact_info')
    else:
        form = ContactInfoForm(instance=contact_info)
    return render(request, 'admin_panel/form_template.html', {
        'form': form,
        'title': 'Contact Information & Business Hours',
        'back_url': 'admin_panel:contact'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_footer_info(request):
    """Edit footer content - about, social links, contact, copyright"""
    footer_info = FooterInfo.get_singleton()
    if request.method == 'POST':
        form = FooterInfoForm(request.POST, instance=footer_info)
        if form.is_valid():
            form.save()
            messages.success(request, 'Footer information updated successfully!')
            return redirect('admin_panel:footer_info')
    else:
        form = FooterInfoForm(instance=footer_info)
    return render(request, 'admin_panel/form_template.html', {
        'form': form,
        'title': 'Footer Information',
        'back_url': 'admin_panel:dashboard'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_google_oauth(request):
    """Edit Google OAuth settings for Gmail/Google sign-in"""
    oauth_settings = GoogleOAuthSettings.get_active_settings()
    if request.method == 'POST':
        form = GoogleOAuthSettingsForm(request.POST, instance=oauth_settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'Google OAuth settings saved! Gmail sign-in is now enabled on login and signup pages.')
            return redirect('admin_panel:google_oauth')
    else:
        form = GoogleOAuthSettingsForm(instance=oauth_settings)
    return render(request, 'admin_panel/google_oauth.html', {
        'form': form,
        'title': 'Google OAuth (Gmail Sign-In)',
        'back_url': 'admin_panel:dashboard',
        'oauth_configured': oauth_settings is not None,
    })


# History Management
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_history(request):
    """Manage history milestones"""
    milestones = HistoryMilestone.objects.all().order_by('order', 'created_at')
    
    context = {
        'milestones': milestones,
    }
    return render(request, 'admin_panel/history.html', context)


# ========== CRUD Views for All Apps ==========

# Home Content CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_notification_banner(request):
    if request.method == 'POST':
        form = NotificationBannerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notification banner added successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = NotificationBannerForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Notification Banner', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_notification_banner(request, pk):
    banner = get_object_or_404(NotificationBanner, pk=pk)
    if request.method == 'POST':
        form = NotificationBannerForm(request.POST, instance=banner)
        if form.is_valid():
            form.save()
            messages.success(request, 'Notification banner updated successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = NotificationBannerForm(instance=banner)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Notification Banner', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_notification_banner(request, pk):
    if request.method == 'POST':
        banner = get_object_or_404(NotificationBanner, pk=pk)
        banner.delete()
        messages.success(request, 'Notification banner deleted successfully!')
    return redirect('admin_panel:home_content')


# Geocoding API for dealer location search
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def geocode_search(request):
    """Search for locations using Nominatim (OpenStreetMap) - free, no API key"""
    query = request.GET.get('q', '').strip()
    if len(query) < 2:
        return JsonResponse({'results': []})
    try:
        params = urllib.parse.urlencode({
            'q': query + ', Pakistan',
            'format': 'json',
            'limit': 8,
            'countrycodes': 'pk',
        })
        url = f'https://nominatim.openstreetmap.org/search?{params}'
        req = urllib.request.Request(url, headers={'User-Agent': 'TheTyreExperts-Admin/1.0'})
        with urllib.request.urlopen(req, timeout=8) as response:
            data = json.loads(response.read().decode())
        results = [{
            'display_name': r.get('display_name', ''),
            'lat': float(r.get('lat', 0)),
            'lon': float(r.get('lon', 0)),
        } for r in data]
        return JsonResponse({'results': results})
    except Exception:
        return JsonResponse({'results': []})


# Dealers CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_dealer(request):
    if request.method == 'POST':
        form = DealerLocationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dealer location added successfully!')
            return redirect('admin_panel:dealers')
    else:
        form = DealerLocationForm()
    return render(request, 'admin_panel/dealer_form.html', {
        'form': form, 'title': 'Add Dealer Location', 'back_url': 'admin_panel:dealers',
        'initial_lat': None, 'initial_lng': None
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_dealer(request, pk):
    dealer = get_object_or_404(DealerLocation, pk=pk)
    if request.method == 'POST':
        form = DealerLocationForm(request.POST, instance=dealer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Dealer location updated successfully!')
            return redirect('admin_panel:dealers')
    else:
        form = DealerLocationForm(instance=dealer)
    return render(request, 'admin_panel/dealer_form.html', {
        'form': form, 'title': 'Edit Dealer Location', 'back_url': 'admin_panel:dealers',
        'initial_lat': float(dealer.latitude), 'initial_lng': float(dealer.longitude)
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_dealer(request, pk):
    if request.method == 'POST':
        dealer = get_object_or_404(DealerLocation, pk=pk)
        dealer.delete()
        messages.success(request, 'Dealer location deleted successfully!')
    return redirect('admin_panel:dealers')


# Reviews CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_review(request):
    if request.method == 'POST':
        form = ReviewForm(request.POST, request.FILES)
        if form.is_valid():
            review = form.save()
            media_formset = ReviewMediaFormSet(request.POST, request.FILES, instance=review)
            if media_formset.is_valid():
                media_formset.save()
                messages.success(request, 'Review added successfully!')
                return redirect('admin_panel:reviews')
            else:
                messages.warning(request, 'Review saved. Please fix the media errors below.')
                form = ReviewForm(instance=review)
        else:
            media_formset = ReviewMediaFormSet(request.POST, request.FILES, instance=Review())
    else:
        form = ReviewForm()
        media_formset = ReviewMediaFormSet(instance=Review())
    return render(request, 'admin_panel/review_form.html', {
        'form': form, 'media_formset': media_formset,
        'title': 'Add Review', 'back_url': 'admin_panel:reviews'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if request.method == 'POST':
        form = ReviewForm(request.POST, request.FILES, instance=review)
        media_formset = ReviewMediaFormSet(request.POST, request.FILES, instance=review)
        if form.is_valid() and media_formset.is_valid():
            form.save()
            media_formset.save()
            messages.success(request, 'Review updated successfully!')
            return redirect('admin_panel:reviews')
    else:
        form = ReviewForm(instance=review)
        media_formset = ReviewMediaFormSet(instance=review)
    return render(request, 'admin_panel/review_form.html', {
        'form': form, 'media_formset': media_formset,
        'title': 'Edit Review', 'back_url': 'admin_panel:reviews'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_review(request, pk):
    if request.method == 'POST':
        review = get_object_or_404(Review, pk=pk)
        review.delete()
        messages.success(request, 'Review deleted successfully!')
    return redirect('admin_panel:reviews')


# News Events CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_news_event(request):
    if request.method == 'POST':
        form = NewsEventForm(request.POST, request.FILES)
        if form.is_valid():
            news_event = form.save()
            media_formset = NewsEventMediaFormSet(request.POST, request.FILES, instance=news_event)
            if media_formset.is_valid():
                media_formset.save()
                messages.success(request, 'News/Event added successfully!')
                return redirect('admin_panel:news_events')
            else:
                messages.warning(request, 'News/Event saved. Please fix the media errors below.')
                form = NewsEventForm(instance=news_event)
        else:
            media_formset = NewsEventMediaFormSet(request.POST, request.FILES, instance=NewsEvent())
    else:
        form = NewsEventForm()
        media_formset = NewsEventMediaFormSet(instance=NewsEvent())
    return render(request, 'admin_panel/news_event_form.html', {
        'form': form, 'media_formset': media_formset,
        'title': 'Add News/Event', 'back_url': 'admin_panel:news_events'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_news_event(request, pk):
    news_event = get_object_or_404(NewsEvent, pk=pk)
    if request.method == 'POST':
        form = NewsEventForm(request.POST, request.FILES, instance=news_event)
        media_formset = NewsEventMediaFormSet(request.POST, request.FILES, instance=news_event)
        if form.is_valid() and media_formset.is_valid():
            form.save()
            media_formset.save()
            messages.success(request, 'News/Event updated successfully!')
            return redirect('admin_panel:news_events')
    else:
        form = NewsEventForm(instance=news_event)
        media_formset = NewsEventMediaFormSet(instance=news_event)
    return render(request, 'admin_panel/news_event_form.html', {
        'form': form, 'media_formset': media_formset,
        'title': 'Edit News/Event', 'back_url': 'admin_panel:news_events'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_news_event(request, pk):
    if request.method == 'POST':
        news_event = get_object_or_404(NewsEvent, pk=pk)
        news_event.delete()
        messages.success(request, 'News/Event deleted successfully!')
    return redirect('admin_panel:news_events')


# About CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_ceo_vision(request):
    if request.method == 'POST':
        form = CEOVisionForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'CEO Vision added successfully!')
            return redirect('admin_panel:about')
    else:
        form = CEOVisionForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add CEO Vision', 'back_url': 'admin_panel:about'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_ceo_vision(request, pk):
    ceo_vision = get_object_or_404(CEOVision, pk=pk)
    if request.method == 'POST':
        form = CEOVisionForm(request.POST, request.FILES, instance=ceo_vision)
        if form.is_valid():
            form.save()
            messages.success(request, 'CEO Vision updated successfully!')
            return redirect('admin_panel:about')
    else:
        form = CEOVisionForm(instance=ceo_vision)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit CEO Vision', 'back_url': 'admin_panel:about'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_ceo_vision(request, pk):
    if request.method == 'POST':
        ceo_vision = get_object_or_404(CEOVision, pk=pk)
        ceo_vision.delete()
        messages.success(request, 'CEO Vision deleted successfully!')
    return redirect('admin_panel:about')


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_team_member(request):
    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Team member added successfully!')
            return redirect('admin_panel:about')
    else:
        form = TeamMemberForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Team Member', 'back_url': 'admin_panel:about'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_team_member(request, pk):
    team_member = get_object_or_404(TeamMember, pk=pk)
    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES, instance=team_member)
        if form.is_valid():
            form.save()
            messages.success(request, 'Team member updated successfully!')
            return redirect('admin_panel:about')
    else:
        form = TeamMemberForm(instance=team_member)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Team Member', 'back_url': 'admin_panel:about'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_team_member(request, pk):
    if request.method == 'POST':
        team_member = get_object_or_404(TeamMember, pk=pk)
        team_member.delete()
        messages.success(request, 'Team member deleted successfully!')
    return redirect('admin_panel:about')


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_welfare_association(request):
    if request.method == 'POST':
        form = WelfareAssociationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Welfare association added successfully!')
            return redirect('admin_panel:about')
    else:
        form = WelfareAssociationForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Welfare Association', 'back_url': 'admin_panel:about'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_welfare_association(request, pk):
    welfare = get_object_or_404(WelfareAssociation, pk=pk)
    if request.method == 'POST':
        form = WelfareAssociationForm(request.POST, request.FILES, instance=welfare)
        if form.is_valid():
            form.save()
            messages.success(request, 'Welfare association updated successfully!')
            return redirect('admin_panel:about')
    else:
        form = WelfareAssociationForm(instance=welfare)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Welfare Association', 'back_url': 'admin_panel:about'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_welfare_association(request, pk):
    if request.method == 'POST':
        welfare = get_object_or_404(WelfareAssociation, pk=pk)
        welfare.delete()
        messages.success(request, 'Welfare association deleted successfully!')
    return redirect('admin_panel:about')


# Services CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_service(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            service = form.save()
            image_formset = ServiceImageFormSet(request.POST, request.FILES, instance=service)
            if image_formset.is_valid():
                image_formset.save()
                messages.success(request, 'Service added successfully!')
                return redirect('admin_panel:services')
            else:
                messages.error(request, 'Please fix the image errors below.')
                image_formset = ServiceImageFormSet(request.POST, request.FILES, instance=service)
        else:
            image_formset = ServiceImageFormSet(request.POST, request.FILES, instance=Service())
    else:
        form = ServiceForm()
        image_formset = ServiceImageFormSet(instance=Service())
    return render(request, 'admin_panel/service_form.html', {
        'form': form, 'image_formset': image_formset,
        'title': 'Add Service', 'back_url': 'admin_panel:services'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_service(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES, instance=service)
        image_formset = ServiceImageFormSet(request.POST, request.FILES, instance=service)
        if form.is_valid() and image_formset.is_valid():
            form.save()
            image_formset.save()
            messages.success(request, 'Service updated successfully!')
            return redirect('admin_panel:services')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        form = ServiceForm(instance=service)
        image_formset = ServiceImageFormSet(instance=service)
    return render(request, 'admin_panel/service_form.html', {
        'form': form, 'image_formset': image_formset,
        'title': 'Edit Service', 'back_url': 'admin_panel:services'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_service(request, pk):
    if request.method == 'POST':
        service = get_object_or_404(Service, pk=pk)
        service.delete()
        messages.success(request, 'Service deleted successfully!')
    return redirect('admin_panel:services')


# Careers CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_job(request):
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job added successfully!')
            return redirect('admin_panel:careers')
    else:
        form = JobForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Job', 'back_url': 'admin_panel:careers'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('admin_panel:careers')
    else:
        form = JobForm(instance=job)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Job', 'back_url': 'admin_panel:careers'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_job(request, pk):
    if request.method == 'POST':
        job = get_object_or_404(Job, pk=pk)
        job.delete()
        messages.success(request, 'Job deleted successfully!')
    return redirect('admin_panel:careers')


# History CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_history_milestone(request):
    if request.method == 'POST':
        form = HistoryMilestoneForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'History milestone added successfully!')
            return redirect('admin_panel:history')
    else:
        form = HistoryMilestoneForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add History Milestone', 'back_url': 'admin_panel:history'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_history_milestone(request, pk):
    milestone = get_object_or_404(HistoryMilestone, pk=pk)
    if request.method == 'POST':
        form = HistoryMilestoneForm(request.POST, request.FILES, instance=milestone)
        if form.is_valid():
            form.save()
            messages.success(request, 'History milestone updated successfully!')
            return redirect('admin_panel:history')
    else:
        form = HistoryMilestoneForm(instance=milestone)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit History Milestone', 'back_url': 'admin_panel:history'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_history_milestone(request, pk):
    if request.method == 'POST':
        milestone = get_object_or_404(HistoryMilestone, pk=pk)
        milestone.delete()
        messages.success(request, 'History milestone deleted successfully!')
    return redirect('admin_panel:history')


# Main Slider CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_main_slider(request, pk):
    slider = get_object_or_404(MainSlider, pk=pk)
    if request.method == 'POST':
        form = MainSliderForm(request.POST, instance=slider)
        if form.is_valid():
            form.save()
            messages.success(request, 'Main slider updated successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = MainSliderForm(instance=slider)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Main Slider', 'back_url': 'admin_panel:home_content'})


# Slider Image CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_slider_image(request):
    if request.method == 'POST':
        form = SliderImageForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Slider image added successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = SliderImageForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Slider Image', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_slider_image(request, pk):
    slider_image = get_object_or_404(SliderImage, pk=pk)
    if request.method == 'POST':
        form = SliderImageForm(request.POST, request.FILES, instance=slider_image)
        if form.is_valid():
            form.save()
            messages.success(request, 'Slider image updated successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = SliderImageForm(instance=slider_image)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Slider Image', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_slider_image(request, pk):
    if request.method == 'POST':
        slider_image = get_object_or_404(SliderImage, pk=pk)
        slider_image.delete()
        messages.success(request, 'Slider image deleted successfully!')
    return redirect('admin_panel:home_content')


# Hot Sales Products CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_hot_sales_product(request):
    if request.method == 'POST':
        form = HotSalesProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hot sales product added successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = HotSalesProductForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Hot Sales Product', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_hot_sales_product(request, pk):
    product = get_object_or_404(HotSalesProduct, pk=pk)
    if request.method == 'POST':
        form = HotSalesProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Hot sales product updated successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = HotSalesProductForm(instance=product)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Hot Sales Product', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_hot_sales_product(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(HotSalesProduct, pk=pk)
        product.delete()
        messages.success(request, 'Hot sales product deleted successfully!')
    return redirect('admin_panel:home_content')


# Service Van Images CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_service_van_image(request):
    if request.method == 'POST':
        form = ServiceVanImageForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service van image added successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = ServiceVanImageForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Service Van Image', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_service_van_image(request, pk):
    image = get_object_or_404(ServiceVanImage, pk=pk)
    if request.method == 'POST':
        form = ServiceVanImageForm(request.POST, request.FILES, instance=image)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service van image updated successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = ServiceVanImageForm(instance=image)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Service Van Image', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_service_van_image(request, pk):
    if request.method == 'POST':
        image = get_object_or_404(ServiceVanImage, pk=pk)
        image.delete()
        messages.success(request, 'Service van image deleted successfully!')
    return redirect('admin_panel:home_content')


# Tyre Pattern CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_tyre_pattern(request):
    if request.method == 'POST':
        form = TyrePatternForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tyre pattern added successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = TyrePatternForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Tyre Pattern', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_tyre_pattern(request, pk):
    pattern = get_object_or_404(TyrePattern, pk=pk)
    if request.method == 'POST':
        form = TyrePatternForm(request.POST, request.FILES, instance=pattern)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tyre pattern updated successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = TyrePatternForm(instance=pattern)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Tyre Pattern', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_tyre_pattern(request, pk):
    if request.method == 'POST':
        pattern = get_object_or_404(TyrePattern, pk=pk)
        pattern.delete()
        messages.success(request, 'Tyre pattern deleted successfully!')
    return redirect('admin_panel:home_content')


# Customer Review Images CRUD
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_customer_review_image(request):
    if request.method == 'POST':
        form = CustomerReviewImageForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer review image added successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = CustomerReviewImageForm()
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Add Customer Review Image', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_customer_review_image(request, pk):
    image = get_object_or_404(CustomerReviewImage, pk=pk)
    if request.method == 'POST':
        form = CustomerReviewImageForm(request.POST, request.FILES, instance=image)
        if form.is_valid():
            form.save()
            messages.success(request, 'Customer review image updated successfully!')
            return redirect('admin_panel:home_content')
    else:
        form = CustomerReviewImageForm(instance=image)
    return render(request, 'admin_panel/form_template.html', {'form': form, 'title': 'Edit Customer Review Image', 'back_url': 'admin_panel:home_content'})


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_customer_review_image(request, pk):
    if request.method == 'POST':
        image = get_object_or_404(CustomerReviewImage, pk=pk)
        image.delete()
        messages.success(request, 'Customer review image deleted successfully!')
    return redirect('admin_panel:home_content')


# Service Zones CRUD (fitting locations with price per tyre)
@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def manage_service_zones(request):
    """Manage service zones (fitting locations) with price per tyre"""
    service_zones = ServiceZone.objects.all().order_by('order', 'name')
    context = {'service_zones': service_zones}
    return render(request, 'admin_panel/service_zones.html', context)


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def add_service_zone(request):
    if request.method == 'POST':
        form = ServiceZoneForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service zone added successfully!')
            return redirect('admin_panel:service_zones')
    else:
        form = ServiceZoneForm()
    return render(request, 'admin_panel/form_template.html', {
        'form': form, 'title': 'Add Service Zone', 'back_url': 'admin_panel:service_zones'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def edit_service_zone(request, pk):
    zone = get_object_or_404(ServiceZone, pk=pk)
    if request.method == 'POST':
        form = ServiceZoneForm(request.POST, instance=zone)
        if form.is_valid():
            form.save()
            messages.success(request, 'Service zone updated successfully!')
            return redirect('admin_panel:service_zones')
    else:
        form = ServiceZoneForm(instance=zone)
    return render(request, 'admin_panel/form_template.html', {
        'form': form, 'title': 'Edit Service Zone', 'back_url': 'admin_panel:service_zones'
    })


@user_passes_test(is_staff_or_superuser, login_url='admin_panel:login')
def delete_service_zone(request, pk):
    if request.method == 'POST':
        zone = get_object_or_404(ServiceZone, pk=pk)
        zone_name = zone.name
        zone.delete()
        messages.success(request, f'Service zone "{zone_name}" has been deleted successfully.')
    return redirect('admin_panel:service_zones')
