from django.shortcuts import render
from .models import HistoryMilestone

def index(request):
    """History page view"""
    milestones = HistoryMilestone.objects.filter(is_active=True).order_by('order', 'created_at')
    context = {
        'milestones': milestones
    }
    return render(request, 'history/index.html', context)
