from django.db import models
from django.utils import timezone


class ContactInfo(models.Model):
    """Singleton model for contact page info - address, phone, email, business hours"""
    address = models.TextField(
        default='217C Broadway Commercial, D.H.A. Commercial Broadway DHA Phase 8, Lahore, 54940',
        help_text="Business address"
    )
    phone = models.CharField(
        max_length=50,
        default='0336-4242406',
        help_text="Contact phone number"
    )
    email = models.EmailField(
        default='mudasserkhan@hotmail.com',
        help_text="Contact email"
    )
    hours_weekdays = models.CharField(
        max_length=100,
        default='9:00 AM - 6:00 PM',
        help_text="Monday - Friday hours"
    )
    hours_saturday = models.CharField(
        max_length=100,
        default='10:00 AM - 4:00 PM',
        help_text="Saturday hours"
    )
    hours_sunday = models.CharField(
        max_length=100,
        default='Closed',
        help_text="Sunday hours"
    )
    map_embed_url = models.URLField(
        blank=True,
        null=True,
        help_text="Google Maps embed URL (optional)"
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Contact Info"
        verbose_name_plural = "Contact Info"

    def __str__(self):
        return "Contact Information"

    @classmethod
    def get_singleton(cls):
        """Get or create the single ContactInfo instance"""
        obj, _ = cls.objects.get_or_create(pk=1, defaults={
            'address': '217C Broadway Commercial, D.H.A. Commercial Broadway DHA Phase 8, Lahore, 54940',
            'phone': '0336-4242406',
            'email': 'mudasserkhan@hotmail.com',
            'hours_weekdays': '9:00 AM - 6:00 PM',
            'hours_saturday': '10:00 AM - 4:00 PM',
            'hours_sunday': 'Closed',
        })
        return obj


class Contact(models.Model):
    """Model to store contact form submissions"""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    is_read = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Contact Submission'
        verbose_name_plural = 'Contact Submissions'
    
    def __str__(self):
        return f"{self.name} - {self.subject} ({self.created_at.strftime('%Y-%m-%d')})"
