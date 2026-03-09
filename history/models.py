from django.db import models
from django.utils.html import format_html

class HistoryMilestone(models.Model):
    """Model for timeline milestones in the history page"""
    year = models.CharField(max_length=50, help_text="Year or label (e.g., '1987', 'Today')")
    title = models.CharField(max_length=200)
    description = models.TextField(help_text="Description of the milestone")
    image = models.ImageField(upload_to='history/milestones/', blank=True, null=True, help_text="Image to display opposite the text")
    order = models.PositiveIntegerField(default=0, help_text="Order in which milestones appear (lower numbers first)")
    is_active = models.BooleanField(default=True, help_text="Whether this milestone is displayed")
    is_special = models.BooleanField(default=False, help_text="Special styling for milestones like 'Current Location'")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('order', 'created_at')
        verbose_name = 'History Milestone'
        verbose_name_plural = 'History Milestones'

    def __str__(self):
        return f"{self.year} - {self.title}"
    
    def image_preview(self):
        """Display image preview in admin"""
        if self.image:
            return format_html(
                '<img src="{}" style="max-width: 200px; max-height: 150px; object-fit: cover; border-radius: 8px;" />',
                self.image.url
            )
        return "No image uploaded"
    image_preview.short_description = 'Image Preview'
