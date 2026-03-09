from django.db import models
from django.core.validators import MinValueValidator
import re

class NewsEvent(models.Model):
    """News or Event model with order for display"""
    title = models.CharField(
        max_length=200,
        help_text="News/Event title"
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="News/Event description or content"
    )
    event_date = models.DateField(
        blank=True,
        null=True,
        help_text="Event date (optional, for events)"
    )
    location = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Event location (optional)"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Show this news/event on the website"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "News & Event"
        verbose_name_plural = "News & Events"
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.title} - Order {self.order}"


class NewsEventMedia(models.Model):
    """Media items (images/videos) for news/events with text"""
    
    MEDIA_TYPE_CHOICES = [
        ('image', 'Image'),
        ('video', 'Video'),
    ]
    
    news_event = models.ForeignKey(
        NewsEvent,
        on_delete=models.CASCADE,
        related_name='media_items',
        help_text="News/Event this media belongs to"
    )
    media_type = models.CharField(
        max_length=10,
        choices=MEDIA_TYPE_CHOICES,
        default='image',
        help_text="Type of media: Image or Video"
    )
    image = models.ImageField(
        upload_to='news_events/',
        blank=True,
        null=True,
        help_text="Image file (required if media type is Image)"
    )
    video = models.FileField(
        upload_to='news_events/videos/',
        blank=True,
        null=True,
        help_text="Video file (required if media type is Video)"
    )
    video_url = models.URLField(
        blank=True,
        null=True,
        help_text="Video URL (YouTube, Vimeo, etc.) - alternative to video file"
    )
    text = models.TextField(
        blank=True,
        null=True,
        help_text="Text description or caption for this media"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Display order within the news/event (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Show this media item"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "News/Event Media"
        verbose_name_plural = "News/Event Media"
        ordering = ['order', 'created_at']

    def __str__(self):
        media_type_display = self.get_media_type_display()
        return f"{self.news_event.title} - {media_type_display} {self.order}"
    
    def get_embed_url(self):
        """Convert YouTube/Vimeo URLs to embed format"""
        if not self.video_url:
            return None
        
        url = self.video_url.strip()
        
        # Check if already an embed URL
        if 'youtube.com/embed' in url or 'youtu.be' in url or 'vimeo.com/video' in url:
            # YouTube embed format
            youtube_embed_match = re.search(r'youtube\.com/embed/([a-zA-Z0-9_-]+)', url)
            if youtube_embed_match:
                return url
            
            # YouTube short URL
            youtube_short_match = re.search(r'youtu\.be/([a-zA-Z0-9_-]+)', url)
            if youtube_short_match:
                video_id = youtube_short_match.group(1)
                return f'https://www.youtube.com/embed/{video_id}'
            
            # Vimeo embed format
            vimeo_embed_match = re.search(r'vimeo\.com/video/(\d+)', url)
            if vimeo_embed_match:
                return url
            
            return url
        
        # Convert YouTube watch URL to embed
        youtube_match = re.search(r'(?:youtube\.com/watch\?v=|youtube\.com/embed/)([a-zA-Z0-9_-]+)', url)
        if youtube_match:
            video_id = youtube_match.group(1)
            return f'https://www.youtube.com/embed/{video_id}'
        
        # Convert Vimeo URL to embed
        vimeo_match = re.search(r'vimeo\.com/(\d+)', url)
        if vimeo_match:
            video_id = vimeo_match.group(1)
            return f'https://player.vimeo.com/video/{video_id}'
        
        # Return as-is if no match (might be other video platform)
        return url
