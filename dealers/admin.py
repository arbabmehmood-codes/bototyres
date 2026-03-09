from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import DealerLocation
from .validators import validate_pakistan_coordinates, validate_phone_number, validate_coordinates_together
from .utils import invalidate_dealers_cache

# Register your models here.

class DealerLocationAdminForm(forms.ModelForm):
    """Custom form with map widget for location selection and validation"""
    
    class Meta:
        model = DealerLocation
        fields = '__all__'
        widgets = {
            'latitude': forms.TextInput(attrs={
                'readonly': True,
                'class': 'readonly-coord-input',
            }),
            'longitude': forms.TextInput(attrs={
                'readonly': True,
                'class': 'readonly-coord-input',
            }),
            'phone_number': forms.TextInput(attrs={
                'placeholder': 'e.g., 0300-1234567 or 042-1234567',
            }),
        }
        help_texts = {
            'phone_number': 'Enter phone number in Pakistan format: 03XX-XXXXXXX (mobile) or 042-XXXXXXX (landline)',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make fields required
        self.fields['latitude'].required = True
        self.fields['longitude'].required = True
    
    def clean(self):
        """Custom form validation"""
        cleaned_data = super().clean()
        latitude = cleaned_data.get('latitude')
        longitude = cleaned_data.get('longitude')
        phone_number = cleaned_data.get('phone_number')
        
        # Validate coordinates together
        if latitude and longitude:
            try:
                validate_coordinates_together(latitude, longitude)
                validate_pakistan_coordinates(latitude, 'latitude')
                validate_pakistan_coordinates(longitude, 'longitude')
            except Exception as e:
                raise forms.ValidationError({
                    'latitude': str(e),
                    'longitude': str(e),
                })
        
        # Validate phone number
        if phone_number:
            try:
                validate_phone_number(phone_number)
            except Exception as e:
                raise forms.ValidationError({
                    'phone_number': str(e),
                })
        
        return cleaned_data


@admin.register(DealerLocation)
class DealerLocationAdmin(admin.ModelAdmin):
    """Admin interface for managing dealer locations"""
    
    form = DealerLocationAdminForm
    list_display = (
        'coordinates_display', 
        'is_active', 
        'created_at',
        'view_on_map_link',
    )
    list_filter = ('is_active', 'created_at', 'updated_at')
    search_fields = ()
    list_editable = ('is_active',)
    list_per_page = 25
    
    fieldsets = (
        ('Dealer Information', {
            'fields': ('is_active',),
            'description': 'Enter the dealer name and contact information.',
        }),
        ('Location Selection', {
            'fields': ('latitude', 'longitude'),
            'description': 'Use the map below to search for a location and click to set coordinates, or search by city name. Coordinates must be within Pakistan bounds.',
            'classes': ('map-location-section',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    actions = ['activate_dealers', 'deactivate_dealers', 'export_to_csv']
    
    class Media:
        css = {
            'all': (
                'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
                'dealers/css/admin_map_widget.css',
            )
        }
        js = (
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
            'dealers/js/admin_map_widget.js',
        )
    
    def formatted_phone_display(self, obj):
        """Display formatted phone number"""
        if obj.phone_number:
            return format_html('<span style="font-family: monospace;">{}</span>', obj.get_formatted_phone())
        return '-'
    formatted_phone_display.short_description = 'Phone Number'
    
    def coordinates_display(self, obj):
        """Display coordinates in a readable format"""
        if obj.latitude and obj.longitude:
            lat_str = f'{float(obj.latitude):.6f}'
            lng_str = f'{float(obj.longitude):.6f}'
            return format_html(
                '<span style="font-family: monospace;">{}, {}</span>',
                lat_str,
                lng_str
            )
        return '-'
    coordinates_display.short_description = 'Coordinates'
    
    def view_on_map_link(self, obj):
        """Link to view dealer on frontend map"""
        if obj.id:
            url = reverse('dealers:index')
            return format_html(
                '<a href="{}" target="_blank">View on Map</a>',
                url
            )
        return '-'
    view_on_map_link.short_description = 'Map'
    
    def activate_dealers(self, request, queryset):
        """Bulk action to activate dealers"""
        count = queryset.update(is_active=True)
        invalidate_dealers_cache()
        self.message_user(request, f'{count} dealer(s) activated successfully.')
    activate_dealers.short_description = 'Activate selected dealers'
    
    def deactivate_dealers(self, request, queryset):
        """Bulk action to deactivate dealers"""
        count = queryset.update(is_active=False)
        invalidate_dealers_cache()
        self.message_user(request, f'{count} dealer(s) deactivated successfully.')
    deactivate_dealers.short_description = 'Deactivate selected dealers'
    
    def export_to_csv(self, request, queryset):
        """Export selected dealers to CSV"""
        import csv
        from django.http import HttpResponse
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="dealers_export.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Latitude', 'Longitude', 'Active'])
        
        for dealer in queryset:
            writer.writerow([
                dealer.latitude,
                dealer.longitude,
                'Yes' if dealer.is_active else 'No',
            ])
        
        return response
    export_to_csv.short_description = 'Export selected dealers to CSV'
    
    def save_model(self, request, obj, form, change):
        """Override save to invalidate cache"""
        super().save_model(request, obj, form, change)
        invalidate_dealers_cache()
    
    def delete_model(self, request, obj):
        """Override delete to invalidate cache"""
        super().delete_model(request, obj)
        invalidate_dealers_cache()
    
    def delete_queryset(self, request, queryset):
        """Override bulk delete to invalidate cache"""
        super().delete_queryset(request, queryset)
        invalidate_dealers_cache()
