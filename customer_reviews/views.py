from django.shortcuts import render
from .models import Review

def index(request):
    """Display all active customer reviews with their media"""
    reviews = Review.objects.filter(is_active=True).prefetch_related(
        'media_items'
    ).order_by('order', 'created_at')
    
    context = {
        'reviews': reviews,
    }
    return render(request, 'customer_reviews/index.html', context)
