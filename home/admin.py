from django.contrib import admin
from django.utils.html import format_html
from django import forms
from .models import NotificationBanner, MainSlider, SliderImage, HotSalesProduct, TyrePattern, ServiceVanImage, CustomerReviewImage

# Register your models here.

class NotificationBannerForm(forms.ModelForm):
    class Meta:
        model = NotificationBanner
        fields = '__all__'
        widgets = {
            'custom_color_code': forms.TextInput(attrs={
                'type': 'text',
                'placeholder': '#FF5733 or #dc3545',
                'pattern': '^#[0-9A-Fa-f]{6}$',
                'style': 'width: 150px;',
                'maxlength': '7'
            }),
        }

@admin.register(NotificationBanner)
class NotificationBannerAdmin(admin.ModelAdmin):
    form = NotificationBannerForm
    list_display = ('message_preview', 'color_display', 'is_active', 'scroll_speed', 'created_at', 'updated_at')
    list_filter = ('is_active', 'background_color', 'created_at')
    search_fields = ('message',)
    list_editable = ('is_active',)
    
    fieldsets = (
        ('Home', {
            'fields': ('message', 'background_color', 'custom_color_code', 'scroll_speed', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    class Media:
        js = ('home/js/color_picker.js',)
    
    def message_preview(self, obj):
        return obj.message[:60] + '...' if len(obj.message) > 60 else obj.message
    message_preview.short_description = 'Message'
    
    def color_display(self, obj):
        if obj.custom_color_code:
            return format_html(
                '<div style="display: flex; align-items: center; gap: 10px;">'
                '<span>Custom: </span>'
                '<span style="display: inline-block; width: 30px; height: 20px; background-color: {}; border: 1px solid #ccc; border-radius: 3px;"></span>'
                '<span>{}</span>'
                '</div>',
                obj.custom_color_code,
                obj.custom_color_code
            )
        return obj.get_background_color_display() or 'None'
    color_display.short_description = 'Background Color'


class SliderImageInline(admin.TabularInline):
    model = SliderImage
    extra = 1
    fields = ('image', 'image_preview', 'title', 'order', 'is_active')
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        if obj and obj.pk and obj.image:
            return format_html('<img src="{}" style="max-width: 100px; max-height: 60px; object-fit: cover;" />', obj.image.url)
        return "Upload image to see preview"
    image_preview.short_description = 'Preview'


@admin.register(MainSlider)
class MainSliderAdmin(admin.ModelAdmin):
    inlines = [SliderImageInline]
    list_display = ('title', 'is_active', 'slider_interval', 'image_count', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title',)
    list_editable = ('is_active',)
    
    fieldsets = (
        ('Home', {
            'fields': ('title', 'is_active', 'slider_interval')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    
    def image_count(self, obj):
        if obj.pk:
            return obj.images.filter(is_active=True).count()
        return 0
    image_count.short_description = 'Active Images'
    
    def has_add_permission(self, request):
        # Only allow one MainSlider instance
        if MainSlider.objects.exists():
            return False
        return super().has_add_permission(request)
    
    def has_delete_permission(self, request, obj=None):
        # Prevent deletion of the MainSlider (optional - you can remove this if you want to allow deletion)
        return False
    
    def get_queryset(self, request):
        # Ensure we always work with the single MainSlider instance
        qs = super().get_queryset(request)
        if not qs.exists():
            # Create the MainSlider if it doesn't exist
            MainSlider.objects.create(title="Main Slider", is_active=True)
            qs = super().get_queryset(request)
        return qs


@admin.register(HotSalesProduct)
class HotSalesProductAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'get_display_name', 'get_display_price', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'tyre__name')
    list_editable = ('order', 'is_active')
    ordering = ('order', '-created_at')
    
    fieldsets = (
        ('Product Link', {
            'fields': ('tyre',),
            'description': 'Link to an existing tyre product. If linked, name, image, and price will be auto-filled from the tyre.'
        }),
        ('Custom Product (if not linked to tyre)', {
            'fields': ('name', 'image', 'price'),
            'description': 'Enter custom product details if not linking to an existing tyre.'
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    
    def image_preview(self, obj):
        img = obj.get_image()
        if img:
            return format_html('<img src="{}" style="max-width: 100px; max-height: 100px; object-fit: cover; border-radius: 4px;" />', img.url)
        return "No image"
    image_preview.short_description = 'Preview'
    
    def get_display_name(self, obj):
        return obj.get_name()
    get_display_name.short_description = 'Name'
    
    def get_display_price(self, obj):
        return f"Rs {obj.get_price()}"
    get_display_price.short_description = 'Price'


@admin.register(TyrePattern)
class TyrePatternAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name',)
    list_editable = ('order', 'is_active')
    ordering = ('order', '-created_at')
    
    fieldsets = (
        ('Home', {
            'fields': ('name', 'image', 'order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    
    def image_preview(self, obj):
        if obj and obj.pk and obj.image:
            return format_html('<img src="{}" style="max-width: 100px; max-height: 100px; object-fit: cover; border-radius: 4px;" />', obj.image.url)
        return "Upload image to see preview"
    image_preview.short_description = 'Preview'


@admin.register(ServiceVanImage)
class ServiceVanImageAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name',)
    list_editable = ('order', 'is_active')
    ordering = ('order', '-created_at')
    
    fieldsets = (
        ('Home', {
            'fields': ('name', 'image', 'order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    
    def image_preview(self, obj):
        if obj and obj.pk and obj.image:
            return format_html('<img src="{}" style="max-width: 100px; max-height: 100px; object-fit: cover; border-radius: 4px;" />', obj.image.url)
        return "Upload image to see preview"
    image_preview.short_description = 'Preview'


@admin.register(CustomerReviewImage)
class CustomerReviewImageAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'image_type', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'image_type', 'created_at')
    search_fields = ('name',)
    list_editable = ('order', 'is_active', 'image_type')
    ordering = ('order', '-created_at')
    
    fieldsets = (
        ('Home', {
            'fields': ('name', 'image', 'image_type', 'order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    
    def image_preview(self, obj):
        if obj and obj.pk and obj.image:
            return format_html('<img src="{}" style="max-width: 100px; max-height: 100px; object-fit: cover; border-radius: 4px;" />', obj.image.url)
        return "Upload image to see preview"
    image_preview.short_description = 'Preview'
