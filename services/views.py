from django.shortcuts import render
from .models import Service

def index(request):
    """Services page view"""
    services = Service.objects.filter(is_active=True).prefetch_related('images').order_by('order', 'created_at')
    
    context = {
        'services': services,
    }
    return render(request, 'services/index.html', context)
