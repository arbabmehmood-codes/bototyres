"""
Django signals for the dealers app
"""
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import DealerLocation
from .utils import invalidate_dealers_cache


@receiver(post_save, sender=DealerLocation)
def dealer_saved(sender, instance, **kwargs):
    """
    Signal handler for when a dealer is saved.
    Invalidates the cache to ensure fresh data.
    """
    invalidate_dealers_cache()


@receiver(post_delete, sender=DealerLocation)
def dealer_deleted(sender, instance, **kwargs):
    """
    Signal handler for when a dealer is deleted.
    Invalidates the cache to ensure fresh data.
    """
    invalidate_dealers_cache()

