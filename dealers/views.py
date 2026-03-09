import json
import logging
from django.shortcuts import render
from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import DealerLocation
from .utils import serialize_dealers, serialize_dealer, get_dealers_cached, calculate_map_bounds, find_nearest_dealers
from .constants import PAKISTAN_CENTER, MAP_ZOOM_LEVELS

logger = logging.getLogger(__name__)


def index(request):
    """
    Dealers location page view with map showing all active dealer locations.
    
    Handles error cases gracefully and provides a good user experience.
    """
    try:
        # Try to get cached dealers first
        dealers_data = get_dealers_cached()
        dealers = DealerLocation.objects.filter(is_active=True)
        
        # Calculate map bounds if we have dealers
        map_bounds = calculate_map_bounds(dealers_data) if dealers_data else None
        
        context = {
            'dealers': dealers,
            'dealers_json': dealers_data,
            'map_center': PAKISTAN_CENTER,
            'map_zoom': MAP_ZOOM_LEVELS['country'],
            'map_bounds': map_bounds,
        }
        
        return render(request, 'dealers/index.html', context)
    
    except Exception as e:
        logger.error(f"Error loading dealers page: {str(e)}", exc_info=True)
        # Return page with empty dealers list on error
        context = {
            'dealers': DealerLocation.objects.none(),
            'dealers_json': [],
            'map_center': PAKISTAN_CENTER,
            'map_zoom': MAP_ZOOM_LEVELS['country'],
            'map_bounds': None,
            'error_message': 'Unable to load dealer locations. Please try again later.',
        }
        return render(request, 'dealers/index.html', context)


@require_http_methods(["GET"])
def api_dealers(request):
    """
    API endpoint to get dealers data as JSON.
    
    Query parameters:
        - search: Search term for filtering dealers
        - lat: Latitude for finding nearest dealers
        - lng: Longitude for finding nearest dealers
        - limit: Maximum number of results (default: 50)
    """
    try:
        search_term = request.GET.get('search', '').strip()
        lat = request.GET.get('lat')
        lng = request.GET.get('lng')
        limit = int(request.GET.get('limit', 50))
        
        if lat and lng:
            # Find nearest dealers
            try:
                lat_float = float(lat)
                lng_float = float(lng)
                nearest = find_nearest_dealers(lat_float, lng_float, limit=limit)
                dealers_data = [
                    {**serialize_dealer(item['dealer']), 'distance': item['distance']}
                    for item in nearest
                ]
            except ValueError:
                return JsonResponse({'error': 'Invalid coordinates'}, status=400)
        else:
            # Get all active dealers
            dealers = DealerLocation.objects.filter(is_active=True)
            
            # Apply search filter if provided
            if search_term:
                dealers = dealers.filter(
                    Q(name__icontains=search_term) |
                    Q(phone_number__icontains=search_term) |
                    Q(address__icontains=search_term)
                )
            
            dealers = dealers.order_by('name')[:limit]
            dealers_data = serialize_dealers(dealers)
        
        return JsonResponse({
            'success': True,
            'count': len(dealers_data),
            'dealers': dealers_data,
        })
    
    except Exception as e:
        logger.error(f"Error in dealers API: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'error': 'An error occurred while fetching dealers',
        }, status=500)
