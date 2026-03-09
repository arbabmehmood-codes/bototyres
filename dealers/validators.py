"""
Custom validators for the dealers app
"""
import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .constants import PAKISTAN_BOUNDS


def validate_pakistan_coordinates(value, coordinate_type='latitude'):
    """
    Validate that coordinates are within Pakistan bounds
    
    Args:
        value: The coordinate value (Decimal)
        coordinate_type: 'latitude' or 'longitude'
    
    Raises:
        ValidationError: If coordinate is outside Pakistan bounds
    """
    bounds = PAKISTAN_BOUNDS
    
    if coordinate_type == 'latitude':
        if not (bounds['south'] <= float(value) <= bounds['north']):
            raise ValidationError(
                _('Latitude must be between %(south)s and %(north)s (Pakistan bounds).'),
                params={'south': bounds['south'], 'north': bounds['north']},
                code='invalid_latitude'
            )
    elif coordinate_type == 'longitude':
        if not (bounds['west'] <= float(value) <= bounds['east']):
            raise ValidationError(
                _('Longitude must be between %(west)s and %(east)s (Pakistan bounds).'),
                params={'west': bounds['west'], 'east': bounds['east']},
                code='invalid_longitude'
            )


def validate_phone_number(value):
    """
    Validate Pakistan phone number format
    
    Accepts:
    - Mobile: 03XX-XXXXXXX, 03XXXXXXXXX, +923XXXXXXXXX
    - Landline: 042-XXXXXXX, +9242-XXXXXXX
    
    Args:
        value: Phone number string
    
    Raises:
        ValidationError: If phone number format is invalid
    """
    if not value:
        return
    
    # Remove spaces, dashes, and parentheses
    cleaned = re.sub(r'[\s\-\(\)]', '', value)
    
    # Check mobile pattern
    mobile_pattern = r'^(\+92|0)?3\d{9}$'
    # Check landline pattern
    landline_pattern = r'^(\+92|0)?\d{2,3}\d{7}$'
    
    if not (re.match(mobile_pattern, cleaned) or re.match(landline_pattern, cleaned)):
        raise ValidationError(
            _('Invalid phone number format. Use Pakistan format: 03XX-XXXXXXX (mobile) or 042-XXXXXXX (landline).'),
            code='invalid_phone'
        )


def validate_coordinates_together(latitude, longitude):
    """
    Validate that both coordinates are provided together
    
    Args:
        latitude: Latitude value
        longitude: Longitude value
    
    Raises:
        ValidationError: If only one coordinate is provided
    """
    has_lat = latitude is not None and latitude != ''
    has_lng = longitude is not None and longitude != ''
    
    if has_lat != has_lng:
        raise ValidationError(
            _('Both latitude and longitude must be provided together.'),
            code='incomplete_coordinates'
        )

