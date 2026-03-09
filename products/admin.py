from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Q, DecimalField
from django.db.models.functions import Cast
from .models import (
    TyreCategory, Brand, Tyre, TyreImage
)


@admin.register(TyreCategory)
class TyreCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'tyre_count')
    list_filter = ('is_active',)
    search_fields = ('name',)
    
    def tyre_count(self, obj):
        """Show number of tyres for this brand"""
        return obj.tyres.count()
    tyre_count.short_description = "Tyres"


class TyreImageInline(admin.TabularInline):
    model = TyreImage
    extra = 1
    fields = ('image', 'order')


    ordering = ['min_quantity']


@admin.register(Tyre)
class TyreAdmin(admin.ModelAdmin):
    list_display = (
        'name', 'core_size_display', 'width_display', 'profile_display', 'rim_size_display', 
        'current_price_display', 'stock_status', 'is_active'
    )
    list_filter = (
        'is_featured', 'is_bestseller', 'is_active'
    )
    search_fields = (
        'name', 'brand__name',
        # Description search
        'short_description', 'full_description',
    )
    
    def get_search_results(self, request, queryset, search_term):
        """
        Enhanced search that handles:
        - Price search: "5000", "5000-10000", ">5000", "<10000", ">=5000", "<=10000"
        - Size search: "205/60R16", "205/60", "205", "60", "16"
        - Standard text search: name, SKU, brand, description
        """
        if not search_term:
            return queryset, False
        
        search_term = search_term.strip()
        search_lower = search_term.lower()
        use_distinct = False
        
        # Try to parse as size format: 205/60R16 or 205/60/16 or A/B/C
        if '/' in search_term or 'R' in search_term.upper():
            size_str = search_term.replace('R', '/').replace('r', '/').replace(' ', '')
            size_parts = [p.strip() for p in size_str.split('/') if p.strip()]
            
            if len(size_parts) >= 2:
                if len(size_parts) == 3:  # Format: 205/60/16 or A/B/C
                    width = size_parts[0]
                    profile = size_parts[1]
                    rim = size_parts[2]
                    queryset = queryset.filter(
                        width=width, aspect_ratio=profile, rim_diameter=rim
                    )
                    return queryset, use_distinct
                elif len(size_parts) == 2:  # Format: 205/60 or A/B
                    part1 = size_parts[0]
                    part2 = size_parts[1]
                    # Try to determine if it's width/profile or profile/rim
                    # If part1 is numeric and > 100, likely width/profile
                    try:
                        if int(part1) > 100:  # Likely width/profile
                            queryset = queryset.filter(
                                Q(width=part1, aspect_ratio=part2) |
                                Q(width=part1) | Q(aspect_ratio=part2)
                            )
                        else:  # Likely profile/rim
                            queryset = queryset.filter(
                                Q(aspect_ratio=part1, rim_diameter=part2) |
                                Q(aspect_ratio=part1) | Q(rim_diameter=part2)
                            )
                    except ValueError:
                        # Not numeric, treat as text search
                        queryset = queryset.filter(
                            Q(width=part1, aspect_ratio=part2) |
                            Q(width=part1) | Q(aspect_ratio=part2) |
                            Q(aspect_ratio=part1, rim_diameter=part2) |
                            Q(aspect_ratio=part1) | Q(rim_diameter=part2)
                        )
                    return queryset, use_distinct
        
        # Try to parse as price
        try:
            # Price range: "5000-10000" or "5000 to 10000"
            if '-' in search_term or ' to ' in search_lower:
                if '-' in search_term:
                    parts = [p.strip() for p in search_term.split('-')]
                else:
                    parts = [p.strip() for p in search_term.split(' to ', 1)]
                if len(parts) == 2:
                    min_price = float(parts[0])
                    max_price = float(parts[1])
                    queryset = queryset.filter(
                        list_price__gte=min_price, list_price__lte=max_price
                    )
                    return queryset, use_distinct
            # Comparison operators: ">5000", "<10000", ">=5000", "<=10000"
            elif search_term.startswith('>='):
                price = float(search_term[2:].strip())
                queryset = queryset.filter(
                    list_price__gte=price
                )
                return queryset, use_distinct
            elif search_term.startswith('<='):
                price = float(search_term[2:].strip())
                queryset = queryset.filter(
                    list_price__lte=price
                )
                return queryset, use_distinct
            elif search_term.startswith('>'):
                price = float(search_term[1:].strip())
                queryset = queryset.filter(
                    list_price__gt=price
                )
                return queryset, use_distinct
            elif search_term.startswith('<'):
                price = float(search_term[1:].strip())
                queryset = queryset.filter(
                    list_price__lt=price
                )
                return queryset, use_distinct
            # Exact price match
            else:
                price = float(search_term)
                queryset = queryset.filter(
                    list_price=price
                )
                return queryset, use_distinct
        except ValueError:
            pass
        
        # Try as numeric or text size component (width, profile, or rim)
        # First try as exact text match (for letters like A, B, C, D)
        text_match = queryset.filter(
            Q(width__iexact=search_term) |
            Q(aspect_ratio__iexact=search_term) |
            Q(rim_diameter__iexact=search_term)
        )
        if text_match.exists():
            return text_match, use_distinct
        
        # Then try as numeric (for numbers)
        try:
            size_num = int(search_term)
            queryset = queryset.filter(
                Q(width=str(size_num)) |
                Q(aspect_ratio=str(size_num)) |
                Q(rim_diameter=str(size_num))
            )
            return queryset, use_distinct
        except ValueError:
            pass
        
        # Standard text search - combine with super() for default search_fields
        queryset, use_distinct = super().get_search_results(request, queryset, search_term)
        
        # Also search in size fields and price (as text)
        additional_filters = Q(
        )
        queryset = queryset.filter(additional_filters)
        
        return queryset, use_distinct
    readonly_fields = ('name', 'slug', 'sku', 'created_at', 'updated_at')
    inlines = []  # Removed TyreImageInline - images only visible on detail page
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('brand', 'name', 'slug', 'sku', 'main_image'),
            'description': 'Name, slug, and SKU are auto-generated from Brand + Width/ProfileRim (e.g., BOTO 205/60R16). Select brand from dropdown.'
        }),
        ('Core Properties (Required)', {
            'fields': (
                ('width', 'aspect_ratio', 'rim_diameter'),
            ),
            'description': 'The 3 essential size attributes: Width, Profile, Rim Size'
        }),
        ('Pricing (Core Property #4)', {
            'fields': ('list_price',),
            'description': 'Base price for 1 tyre - This is the 4th essential attribute'
        }),
        ('Sale Prices (Optional)', {
            'fields': (
                'is_on_sale',
                'sale_price',
                'sale_price_2_tyres',
                'sale_price_3_tyres',
                'sale_price_4_tyres',
                'sale_price_5_plus_tyres_per_tyre',
            ),
            'description': 'Enable sale by checking "is_on_sale". Set sale prices for quantity discounts. Leave blank to use sale price × quantity. Price for 5+ tyres is per tyre (will be multiplied by quantity).',
            'classes': ('collapse',)
        }),
        ('Additional Specifications', {
            'fields': (
            ),
            'classes': ('collapse',)
        }),
        ('Tyre Features', {
            'fields': ('is_run_flat', 'is_eco', 'is_sport')
        }),
        ('Description', {
            'fields': ('short_description', 'full_description')
        }),
        ('Stock', {
            'fields': ('stock_quantity', 'is_in_stock', 'low_stock_threshold')
        }),
        ('Marketing', {
            'fields': ('is_featured', 'is_bestseller', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def size_display(self, obj):
        return obj.get_size_display()
    size_display.short_description = "Full Size"
    
    def core_size_display(self, obj):
        """Display core size: Width/ProfileRim (e.g., 205/60R16)"""
        return obj.get_core_size_display()
    core_size_display.short_description = "Size (Width/ProfileRim)"
    
    def width_display(self, obj):
        """Width - First part before the slash (can be number or letter)"""
        return obj.width
    width_display.short_description = "Width"
    
    def profile_display(self, obj):
        """Profile - Number or letter after the slash"""
        return obj.aspect_ratio
    profile_display.short_description = "Profile"
    
    def rim_size_display(self, obj):
        """Rim Size - After the 'R' (can be number or letter)"""
        return obj.rim_diameter
    rim_size_display.short_description = "Rim Size"
    
    def current_price_display(self, obj):
        """Display the list price (core property #4)"""
        return f"Rs {obj.list_price}"
    current_price_display.short_description = "Price"
    
    def stock_status(self, obj):
        status = obj.get_stock_status()
        if "Out of Stock" in status:
            color = "#dc3545"
        elif "Low Stock" in status:
            color = "#ffc107"
        else:
            color = "#28a745"
        return format_html('<span style="color: {};">{}</span>', color, status)
    stock_status.short_description = "Stock"


# BulkPricing admin removed - quantity discounts now managed directly in Tyre admin

