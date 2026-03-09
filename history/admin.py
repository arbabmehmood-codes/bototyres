from django.contrib import admin
from django.utils.html import format_html
from .models import HistoryMilestone

@admin.register(HistoryMilestone)
class HistoryMilestoneAdmin(admin.ModelAdmin):
    """Admin interface for History Milestone model"""
    list_display = ('image_preview_list', 'year', 'title', 'order', 'is_active', 'is_special', 'created_at')
    list_filter = ('is_active', 'is_special', 'created_at')
    search_fields = ('year', 'title', 'description')
    ordering = ('order', 'created_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('year', 'title', 'description')
        }),
        ('Image', {
            'fields': ('image', 'image_preview'),
            'classes': ('image-fields',)
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active', 'is_special')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('created_at', 'updated_at', 'image_preview')
    
    def image_preview(self, obj):
        """Display image preview in detail view"""
        if obj and obj.pk and obj.image:
            return format_html(
                '<img src="{}" style="max-width: 400px; max-height: 300px; object-fit: cover; border-radius: 8px; margin-top: 10px;" />',
                obj.image.url
            )
        return "Upload image to see preview"
    image_preview.short_description = 'Image Preview'
    
    def image_preview_list(self, obj):
        """Display image preview in list view"""
        if obj and obj.pk and obj.image:
            return format_html(
                '<img src="{}" style="max-width: 80px; max-height: 80px; object-fit: cover; border-radius: 4px;" />',
                obj.image.url
            )
        return "—"
    image_preview_list.short_description = 'Preview'
