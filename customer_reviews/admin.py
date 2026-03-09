from django.contrib import admin
from django.utils.html import format_html
from .models import Review, ReviewMedia
from .forms import ReviewMediaForm

class ReviewMediaInline(admin.TabularInline):
    """Inline admin for Review Media items"""
    model = ReviewMedia
    form = ReviewMediaForm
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


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin interface for Review model"""
    list_display = ('customer_name', 'title', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('customer_name', 'title', 'description')
    ordering = ('order', 'created_at')
    fieldsets = (
        ('Review Information', {
            'fields': ('customer_name', 'title', 'description')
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
    inlines = [ReviewMediaInline]


# ReviewMediaAdmin removed - media items are managed inline when editing Customer Reviews
# If you need to manage media separately, uncomment the code below:
#
# @admin.register(ReviewMedia)
# class ReviewMediaAdmin(admin.ModelAdmin):
#     """Admin interface for ReviewMedia model"""
#     form = ReviewMediaForm
#     list_display = ('image_preview_list', 'review', 'media_type', 'order', 'is_active', 'created_at')
#     list_filter = ('media_type', 'is_active', 'review', 'created_at')
#     search_fields = ('review__customer_name', 'review__title', 'text')
#     ordering = ('review', 'order', 'created_at')
#     fieldsets = (
#         ('Media Information', {
#             'fields': ('review', 'media_type')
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
