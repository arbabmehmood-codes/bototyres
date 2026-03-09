from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.urls import reverse
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from django.views.decorators.http import require_http_methods
from .models import (
    Tyre, TyreCategory, ServiceZone
)


def index(request):
    """Main products listing page with filters"""
    tyres = Tyre.objects.filter(is_active=True).prefetch_related('images')
    
    # Get filter parameters
    category_id = request.GET.get('category')
    width = request.GET.get('width')
    aspect_ratio = request.GET.get('aspect_ratio')
    rim_diameter = request.GET.get('rim_diameter')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    fuel_efficiency = request.GET.get('fuel_efficiency')
    wet_grip = request.GET.get('wet_grip')
    is_run_flat = request.GET.get('run_flat')
    is_eco = request.GET.get('eco')
    is_sport = request.GET.get('sport')
    is_featured = request.GET.get('featured')
    is_bestseller = request.GET.get('bestseller')
    is_on_sale = request.GET.get('on_sale')
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', 'best_match')
    
    # Apply filters
    if category_id:
        tyres = tyres.filter(category_id=category_id)
    if width:
        tyres = tyres.filter(width=width)
    if aspect_ratio:
        tyres = tyres.filter(aspect_ratio=aspect_ratio)
    if rim_diameter:
        tyres = tyres.filter(rim_diameter=rim_diameter)
    if min_price:
        tyres = tyres.filter(
            Q(sale_price__gte=min_price) | Q(list_price__gte=min_price, sale_price__isnull=True)
        )
    if max_price:
        tyres = tyres.filter(
            Q(sale_price__lte=max_price) | Q(list_price__lte=max_price, sale_price__isnull=True)
        )
    if fuel_efficiency:
        tyres = tyres.filter(fuel_efficiency=fuel_efficiency)
    if wet_grip:
        tyres = tyres.filter(wet_grip=wet_grip)
    if is_run_flat == 'true':
        tyres = tyres.filter(is_run_flat=True)
    if is_eco == 'true':
        tyres = tyres.filter(is_eco=True)
    if is_sport == 'true':
        tyres = tyres.filter(is_sport=True)
    if is_featured == 'true':
        tyres = tyres.filter(is_featured=True)
    if is_bestseller == 'true':
        tyres = tyres.filter(is_bestseller=True)
    if is_on_sale == 'true':
        tyres = tyres.filter(is_on_sale=True)
    
    # Search
    if search_query:
        tyres = tyres.filter(
            Q(name__icontains=search_query) |
            Q(sku__icontains=search_query) |
            Q(full_description__icontains=search_query)
        )
    
    # Sorting
    if sort_by == 'price_low':
        tyres = tyres.extra(
            select={'sort_price': 'COALESCE(sale_price, list_price)'}
        ).order_by('sort_price')
    elif sort_by == 'price_high':
        tyres = tyres.extra(
            select={'sort_price': 'COALESCE(sale_price, list_price)'}
        ).order_by('-sort_price')
    elif sort_by == 'rating':
        tyres = tyres.order_by('-average_rating', '-review_count')
    elif sort_by == 'popular':
        tyres = tyres.order_by('-review_count', '-average_rating')
    else:  # best_match
        tyres = tyres.order_by('-is_featured', '-average_rating', '-review_count')
    
    # Pagination
    paginator = Paginator(tyres, 24)  # 24 products per page
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)
    
    # Get filter options
    categories = TyreCategory.objects.filter(is_active=True).order_by('name')
    # Get available filter values from active tyres (exclude tyres with empty slugs)
    active_tyres_filter = Tyre.objects.filter(is_active=True, slug__isnull=False).exclude(slug='')
    widths = active_tyres_filter.values_list('width', flat=True).distinct().order_by('width')
    aspect_ratios = active_tyres_filter.values_list('aspect_ratio', flat=True).distinct().order_by('aspect_ratio')
    rim_diameters = active_tyres_filter.values_list('rim_diameter', flat=True).distinct().order_by('rim_diameter')
    # Fixed price range for sliders (PKR)
    min_price_range = 1000  # 1k PKR
    max_price_range = 100000  # 100k PKR
    
    context = {
        'tyres': page_obj,
        'categories': categories,
        'widths': widths,
        'aspect_ratios': aspect_ratios,
        'rim_diameters': rim_diameters,
        'min_price_range': min_price_range,
        'max_price_range': max_price_range,
        'total_count': paginator.count,
        'breadcrumbs': [{'label': 'Shop', 'url': None}],
        'current_filters': {
            'category': category_id,
            'width': width,
            'aspect_ratio': aspect_ratio,
            'rim_diameter': rim_diameter,
            'min_price': min_price,
            'max_price': max_price,
            'fuel_efficiency': fuel_efficiency,
            'wet_grip': wet_grip,
            'run_flat': is_run_flat,
            'eco': is_eco,
            'sport': is_sport,
            'featured': is_featured,
            'bestseller': is_bestseller,
            'on_sale': is_on_sale,
            'search': search_query,
            'sort': sort_by,
        }
    }
    
    # If AJAX request, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        tyres_data = []
        for tyre in page_obj:
            tyres_data.append({
                'id': tyre.id,
                'name': tyre.name,
                'brand_name': tyre.brand_name,
                'size': tyre.get_size_display(),
                'list_price': str(tyre.list_price),
                'sale_price': str(tyre.sale_price) if tyre.sale_price else None,
                'current_price': str(tyre.get_current_price()),
                'is_on_sale': tyre.is_on_sale,
                'discount': tyre.get_discount_percentage(),
                'average_rating': str(tyre.average_rating),
                'review_count': tyre.review_count,
                'stock_status': tyre.get_stock_status(),
                'image_url': tyre.main_image.url if tyre.main_image else '',
                'url': tyre.get_absolute_url(),
                'fuel_efficiency': tyre.fuel_efficiency or '',
                'wet_grip': tyre.wet_grip or '',
                'noise_db': tyre.noise_db,
                'is_run_flat': tyre.is_run_flat,
            })
        
        return JsonResponse({
            'tyres': tyres_data,
            'total_count': paginator.count,
            'page_number': page_obj.number,
            'num_pages': paginator.num_pages,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous(),
        })
    
    return render(request, 'products/index.html', context)


def detail(request, slug):
    """Product detail page"""
    tyre = get_object_or_404(Tyre, slug=slug, is_active=True)
    
    # Get related tyres (same brand)
    related_tyres = Tyre.objects.filter(
        is_active=True,
        slug__isnull=False
    ).exclude(id=tyre.id).exclude(slug='')
    
    # Filter by same brand if tyre has a brand
    if tyre.brand:
        related_tyres = related_tyres.filter(brand=tyre.brand)
    
    related_tyres = related_tyres[:4]
    
    # Get approved reviews
    reviews = tyre.reviews.filter(is_approved=True).order_by('-created_at')[:10]
    
    # Service zones for fitting location selection
    service_zones = ServiceZone.objects.filter(is_active=True).order_by('order', 'name')
    
    context = {
        'tyre': tyre,
        'related_tyres': related_tyres,
        'reviews': reviews,
        'service_zones': service_zones,
        'breadcrumbs': [
            {'label': 'Shop', 'url': reverse('products:index')},
            {'label': tyre.name[:50] + ('...' if len(tyre.name) > 50 else ''), 'url': None},
        ],
    }
    
    return render(request, 'products/detail.html', context)


@require_http_methods(["GET"])
def filter_options(request):
    """AJAX endpoint to get available filter options based on current filters"""
    filters = request.GET.dict()
    
    # Build base query
    tyres = Tyre.objects.filter(is_active=True, slug__isnull=False).exclude(slug='')
    
    # Apply existing filters (exclude the filter we're getting options for)
    filter_key = request.GET.get('filter_key')
    
    for key, value in filters.items():
        if key != filter_key and value:
            if key == 'category':
                tyres = tyres.filter(category_id=value)
            elif key == 'width':
                tyres = tyres.filter(width=value)
            elif key == 'aspect_ratio':
                tyres = tyres.filter(aspect_ratio=value)
            elif key == 'rim_diameter':
                tyres = tyres.filter(rim_diameter=value)
    
    # Get available options
    if filter_key == 'category':
        options = list(tyres.values('category_id', 'category__name').distinct())
    elif filter_key == 'width':
        options = list(tyres.values_list('width', flat=True).distinct().order_by('width'))
    elif filter_key == 'aspect_ratio':
        options = list(tyres.values_list('aspect_ratio', flat=True).distinct().order_by('aspect_ratio'))
    elif filter_key == 'rim_diameter':
        options = list(tyres.values_list('rim_diameter', flat=True).distinct().order_by('rim_diameter'))
    else:
        options = []
    
    return JsonResponse({'options': options})




@require_http_methods(["GET"])
def tyre_bulk_pricing(request, tyre_id):
    """AJAX endpoint to get quantity prices for a specific tyre"""
    try:
        tyre = Tyre.objects.get(id=tyre_id, is_active=True)
        
        # Get base price (sale price if on sale, otherwise list price)
        base_price = tyre.sale_price if (tyre.is_on_sale and tyre.sale_price) else tyre.list_price
        
        # Return quantity prices (uses sale prices if on sale, otherwise regular prices)
        return JsonResponse({
            'tyre_id': tyre.id,
            'base_price': str(base_price),
            'is_on_sale': tyre.is_on_sale,
            'quantity_prices': {
                '1': str(tyre.get_price_for_quantity(1)),
                '2': str(tyre.get_price_for_quantity(2)),
                '3': str(tyre.get_price_for_quantity(3)),
                '4': str(tyre.get_price_for_quantity(4)),
                '5': str(tyre.get_price_for_quantity(5)),
            }
        })
    except Tyre.DoesNotExist:
        return JsonResponse({'error': 'Tyre not found'}, status=404)