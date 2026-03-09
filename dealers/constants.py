"""
Constants for the dealers app
"""

# Pakistan geographic bounds
PAKISTAN_BOUNDS = {
    'north': 37.0841,
    'south': 23.6345,
    'east': 77.8375,
    'west': 60.8729,
}

# Pakistan center coordinates
PAKISTAN_CENTER = {
    'latitude': 30.3753,
    'longitude': 69.3451,
}

# Default map zoom levels
MAP_ZOOM_LEVELS = {
    'country': 6,
    'city': 12,
    'street': 15,
    'building': 18,
}

# Common Pakistan cities with coordinates (for quick reference)
PAKISTAN_CITIES = {
    'Lahore': {'lat': 31.5497, 'lng': 74.3436},
    'Karachi': {'lat': 24.8607, 'lng': 67.0011},
    'Islamabad': {'lat': 33.6844, 'lng': 73.0479},
    'Faisalabad': {'lat': 31.4504, 'lng': 73.1350},
    'Rawalpindi': {'lat': 33.5651, 'lng': 73.0169},
    'Multan': {'lat': 30.1575, 'lng': 71.5249},
    'Peshawar': {'lat': 34.0151, 'lng': 71.5249},
    'Quetta': {'lat': 30.1798, 'lng': 66.9750},
    'Sialkot': {'lat': 32.4945, 'lng': 74.5229},
    'Gujranwala': {'lat': 32.1617, 'lng': 74.1883},
}

# Phone number patterns (Pakistan)
PHONE_PATTERNS = {
    'mobile': r'^(\+92|0)?3\d{9}$',  # Mobile: 03XX-XXXXXXX or +923XXXXXXXXX
    'landline': r'^(\+92|0)?\d{2,3}-\d{7}$',  # Landline: 042-XXXXXXX
}

# Geocoding API settings
GEOCODING_API = {
    'base_url': 'https://nominatim.openstreetmap.org',
    'user_agent': 'TheTyreExperts-Admin/1.0',
    'timeout': 10,  # seconds
    'rate_limit_delay': 1,  # seconds between requests
}

