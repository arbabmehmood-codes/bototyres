"""
Django signals for the users app
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import UserProfile

User = get_user_model()


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal handler to automatically create UserProfile when a User is created.
    This ensures that every user has a profile, which is required for the admin interface.
    """
    if created:
        UserProfile.objects.get_or_create(user=instance)

