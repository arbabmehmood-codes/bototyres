"""
Utility functions for the dealers app
"""
import math
from typing import List, Dict, Optional, Tuple
from django.core.cache import cache
from .models import DealerLocation
from .constants import PAKISTAN_CENTER, MAP_ZOOM_LEVELS


def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth.
    
    Uses the Haversine formula to calculate distance between two coordinates.
    
    Args:
        lat1: Latitude of first point
        lon1: Longitude of first point
        lat2: Latitude of second point
        lon2: Longitude of second point
    
    Returns:
        float: Distance in kilometers
    """
    # Earth radius in kilometers
    R = 6371.0
    
    # Convert to radians
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance


def find_nearest_dealers(latitude: float, longitude: float, limit: int = 5, max_distance: Optional[float] = None) -> List[Dict]:
    """
    Find nearest dealers to a given location.
    
    Args:
        latitude: Latitude of the search location
        longitude: Longitude of the search location
        limit: Maximum number of dealers to return
        max_distance: Maximum distance in kilometers (None for no limit)
    
    Returns:
        List of dictionaries with dealer info and distance
    """
    dealers = DealerLocation.objects.filter(is_active=True)
    
    results = []
    for dealer in dealers:
        distance = haversine_distance(
            latitude, longitude,
            float(dealer.latitude), float(dealer.longitude)
        )
        
        if max_distance is None or distance <= max_distance:
            results.append({
                'dealer': dealer,
                'distance': round(distance, 2),
            })
    
    # Sort by distance
    results.sort(key=lambda x: x['distance'])
    
    # Limit results
    return results[:limit]


def serialize_dealer(dealer: DealerLocation) -> Dict:
    """
    Serialize a dealer location to a dictionary.
    
    Args:
        dealer: DealerLocation instance
    
    Returns:
        Dictionary with dealer data
    """
    return {
        'id': dealer.id,
        'latitude': float(dealer.latitude),
        'longitude': float(dealer.longitude),
        'is_active': dealer.is_active,
    }


def serialize_dealers(dealers) -> List[Dict]:
    """
    Serialize multiple dealer locations to a list of dictionaries.
    
    Args:
        dealers: QuerySet or list of DealerLocation instances
    
    Returns:
        List of dictionaries with dealer data
    """
    return [serialize_dealer(dealer) for dealer in dealers]


def get_dealers_cached() -> List[Dict]:
    """
    Get all active dealers with caching.
    
    Returns:
        List of serialized dealer dictionaries
    """
    cache_key = 'dealers:active_locations'
    cached_data = cache.get(cache_key)
    
    if cached_data is None:
        dealers = DealerLocation.objects.filter(is_active=True)
        cached_data = serialize_dealers(dealers)
        # Cache for 1 hour
        cache.set(cache_key, cached_data, 3600)
    
    return cached_data


def invalidate_dealers_cache():
    """
    Invalidate the dealers cache.
    Call this when dealers are added, updated, or deleted.
    """
    cache.delete('dealers:active_locations')


def calculate_map_bounds(dealers: List[Dict]) -> Optional[Dict]:
    """
    Calculate optimal map bounds for a list of dealers.
    
    Args:
        dealers: List of dealer dictionaries with latitude/longitude
    
    Returns:
        Dictionary with bounds or None if no dealers
    """
    if not dealers:
        return None
    
    lats = [d['latitude'] for d in dealers]
    lngs = [d['longitude'] for d in dealers]
    
    return {
        'north': max(lats),
        'south': min(lats),
        'east': max(lngs),
        'west': min(lngs),
        'center_lat': (max(lats) + min(lats)) / 2,
        'center_lng': (max(lngs) + min(lngs)) / 2,
    }

