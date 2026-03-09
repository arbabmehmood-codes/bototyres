from django.shortcuts import render
from .models import NewsEvent

def index(request):
    """Display all active news and events with their media"""
    news_events = NewsEvent.objects.filter(is_active=True).prefetch_related(
        'media_items'
    ).order_by('order', 'created_at')
    
    context = {
        'news_events': news_events,
    }
    return render(request, 'news_events/index.html', context)
