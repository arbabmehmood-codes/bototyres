from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .validators import validate_pakistan_coordinates, validate_phone_number, validate_coordinates_together
from .constants import PAKISTAN_BOUNDS


class DealerLocation(models.Model):
    """
    Model for managing dealer locations with map coordinates.
    
    Stores dealer information including name, contact details, and geographic
    coordinates for display on an interactive map. All coordinates are validated
    to ensure they fall within Pakistan's geographic bounds.
    """
    
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text="Latitude coordinate for map pin (e.g., 31.5497). Must be within Pakistan bounds.",
        validators=[
            MinValueValidator(PAKISTAN_BOUNDS['south']),
            MaxValueValidator(PAKISTAN_BOUNDS['north']),
        ],
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        help_text="Longitude coordinate for map pin (e.g., 74.3436). Must be within Pakistan bounds.",
        validators=[
            MinValueValidator(PAKISTAN_BOUNDS['west']),
            MaxValueValidator(PAKISTAN_BOUNDS['east']),
        ],
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this dealer location is currently displayed",
        db_index=True,  # Index for faster filtering
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Dealer Location"
        verbose_name_plural = "Dealer Locations"
        ordering = []
        indexes = [
            models.Index(fields=['is_active']),
            models.Index(fields=['latitude', 'longitude']),
        ]
    
    def __str__(self):
        return f"Dealer at {self.latitude}, {self.longitude}"
    
    def clean(self):
        """
        Custom model validation.
        Validates coordinates are within Pakistan bounds and coordinates are provided together.
        """
        super().clean()
        
        # Validate coordinates together
        if self.latitude is not None and self.longitude is not None:
            validate_coordinates_together(self.latitude, self.longitude)
            validate_pakistan_coordinates(self.latitude, 'latitude')
            validate_pakistan_coordinates(self.longitude, 'longitude')
        
    
    def save(self, *args, **kwargs):
        """
        Override save to ensure validation runs.
        """
        self.full_clean()
        super().save(*args, **kwargs)
    
    def get_coordinates_dict(self):
        """
        Get coordinates as a dictionary for JSON serialization.
        
        Returns:
            dict: Dictionary with 'latitude' and 'longitude' keys
        """
        return {
            'latitude': float(self.latitude),
            'longitude': float(self.longitude),
        }
    
    def get_formatted_phone(self):
        """
        Format phone number for display.
        
        Returns:
            str: Formatted phone number
        """
        # Remove spaces and dashes
        cleaned = self.phone_number.replace(' ', '').replace('-', '')
        
        # Format mobile numbers
        if cleaned.startswith('03') and len(cleaned) == 11:
            return f"{cleaned[:4]}-{cleaned[4:]}"
        elif cleaned.startswith('+923') and len(cleaned) == 13:
            return f"+92-3{cleaned[4:7]}-{cleaned[7:]}"
        
        return self.phone_number
