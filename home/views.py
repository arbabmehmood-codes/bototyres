from django.shortcuts import render
from .models import NotificationBanner, MainSlider, HotSalesProduct, TyrePattern, ServiceVanImage, CustomerReviewImage

def index(request):
    """Home page view"""
    # Get the active notification banner
    notification_banner = NotificationBanner.objects.filter(is_active=True).first()
    
    # Get the main slider and its active images
    main_slider = MainSlider.objects.filter(is_active=True).first()
    slider_images = []
    slider_interval = 5000
    
    if main_slider:
        slider_images = main_slider.images.filter(is_active=True).order_by('order')
        slider_interval = main_slider.slider_interval
    
    # Get hot sales products (limit to 8 for 2 rows x 4 columns)
    hot_sales_products = HotSalesProduct.objects.filter(is_active=True).order_by('order')[:8]
    
    # Get tyre pattern images (limit to 4 cards)
    tyre_patterns = TyrePattern.objects.filter(is_active=True).order_by('order')[:4]
    
    # Get service van images
    service_van_images = ServiceVanImage.objects.filter(is_active=True).order_by('order')
    
    # Get customer review images (limit to 10 for slider)
    review_images = CustomerReviewImage.objects.filter(is_active=True).order_by('order')[:10]
    
    context = {
        'notification_banner': notification_banner,
        'slider_images': slider_images,
        'slider_interval': slider_interval,
        'hot_sales_products': hot_sales_products,
        'tyre_patterns': tyre_patterns,
        'service_van_images': service_van_images,
        'review_images': review_images,
    }
    return render(request, 'home/home.html', context)
