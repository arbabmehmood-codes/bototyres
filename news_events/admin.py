from django.contrib import admin
from django.utils.html import format_html
from .models import NewsEvent, NewsEventMedia
from .forms import NewsEventMediaForm

class NewsEventMediaInline(admin.TabularInline):
    """Inline admin for News/Event Media items"""
    model = NewsEventMedia
    form = NewsEventMediaForm
    extra = 1
    fields = ('media_type', 'image', 'image_preview', 'video', 'video_url', 'text', 'order', 'is_active')
    readonly_fields = ('image_preview',)
    ordering = ('order',)
    
    def image_preview(self, obj):
        """Display image preview in admin"""
        if obj and obj.pk and obj.image:
            return format_html(
                '<img src="{}" style="max-width: 100px; max-height: 60px; object-fit: cover; border-radius: 4px;" />',
                obj.image.url
            )
        return "Upload image to see preview"
    image_preview.short_description = 'Image Preview'


@admin.register(NewsEvent)
class NewsEventAdmin(admin.ModelAdmin):
    """Admin interface for NewsEvent model"""
    list_display = ('title', 'event_date', 'location', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'event_date', 'created_at')
    search_fields = ('title', 'description', 'location')
    ordering = ('order', 'created_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description')
        }),
        ('Event Details', {
            'fields': ('event_date', 'location'),
            'classes': ('collapse',)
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
    inlines = [NewsEventMediaInline]


# NewsEventMediaAdmin removed - media items are managed inline when editing News & Events
# If you need to manage media separately, uncomment the code below:
#
# @admin.register(NewsEventMedia)
# class NewsEventMediaAdmin(admin.ModelAdmin):
#     """Admin interface for NewsEventMedia model"""
#     form = NewsEventMediaForm
#     list_display = ('image_preview_list', 'news_event', 'media_type', 'order', 'is_active', 'created_at')
#     list_filter = ('media_type', 'is_active', 'news_event', 'created_at')
#     search_fields = ('news_event__title', 'text')
#     ordering = ('news_event', 'order', 'created_at')
#     fieldsets = (
#         ('Media Information', {
#             'fields': ('news_event', 'media_type')
#         }),
#         ('Image', {
#             'fields': ('image', 'image_preview'),
#             'classes': ('image-fields',)
#         }),
#         ('Video', {
#             'fields': ('video', 'video_url'),
#             'classes': ('video-fields',)
#         }),
#         ('Content', {
#             'fields': ('text',)
#         }),
#         ('Display Settings', {
#             'fields': ('order', 'is_active')
#         }),
#         ('Timestamp', {
#             'fields': ('created_at',),
#             'classes': ('collapse',)
#         }),
#     )
#     readonly_fields = ('created_at', 'image_preview')
#     
#     def image_preview(self, obj):
#         """Display image preview in detail view"""
#         if obj and obj.pk and obj.image:
#             return format_html(
#                 '<img src="{}" style="max-width: 300px; max-height: 200px; object-fit: cover; border-radius: 8px; margin-top: 10px;" />',
#                 obj.image.url
#             )
#         return "Upload image to see preview"
#     image_preview.short_description = 'Image Preview'
#     
#     def image_preview_list(self, obj):
#         """Display image preview in list view"""
#         if obj and obj.pk and obj.image:
#             return format_html(
#                 '<img src="{}" style="max-width: 80px; max-height: 80px; object-fit: cover; border-radius: 4px;" />',
#                 obj.image.url
#             )
#         return "—"
#     image_preview_list.short_description = 'Preview'
