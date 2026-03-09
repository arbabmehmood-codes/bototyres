from django.contrib import admin
from .models import Service, ServiceImage

class ServiceImageInline(admin.TabularInline):
    """Inline admin for Service Images"""
    model = ServiceImage
    extra = 1
    fields = ('image', 'alt_text', 'order', 'is_active')
    ordering = ('order',)


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    """Admin interface for Service model"""
    list_display = ('title', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description', 'short_description')
    ordering = ('order', 'created_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'short_description')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at')
    inlines = [ServiceImageInline]


# ServiceImageAdmin removed - images are managed inline when editing Services
# If you need to manage images separately, uncomment the code below:
#
# @admin.register(ServiceImage)
# class ServiceImageAdmin(admin.ModelAdmin):
#     """Admin interface for ServiceImage model"""
#     list_display = ('service', 'order', 'is_active', 'created_at')
#     list_filter = ('is_active', 'service', 'created_at')
#     search_fields = ('service__title', 'alt_text')
#     ordering = ('service', 'order', 'created_at')
#     fieldsets = (
#         ('Image Information', {
#             'fields': ('service', 'image', 'alt_text')
#         }),
#         ('Display Settings', {
#             'fields': ('order', 'is_active')
#         }),
#         ('Timestamp', {
#             'fields': ('created_at',),
#             'classes': ('collapse',)
#         }),
#     )
#     readonly_fields = ('created_at',)
