from django.db import models
from django.core.validators import MinValueValidator

class Service(models.Model):
    """Service model for managing services"""
    title = models.CharField(max_length=200, help_text="Service title")
    description = models.TextField(help_text="Service description")
    short_description = models.TextField(
        max_length=500, 
        blank=True, 
        null=True,
        help_text="Short description (optional)"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Order for display (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Show this service on the website"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"
        ordering = ['order', 'created_at']

    def __str__(self):
        return self.title


class ServiceImage(models.Model):
    """Service images for the slider"""
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='images',
        help_text="Service this image belongs to"
    )
    image = models.ImageField(
        upload_to='services/',
        help_text="Service image"
    )
    alt_text = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Alternative text for the image"
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text="Order for display in slider (lower numbers appear first)"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Show this image in the slider"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Service Image"
        verbose_name_plural = "Service Images"
        ordering = ['order', 'created_at']

    def __str__(self):
        return f"{self.service.title} - Image {self.order}"
