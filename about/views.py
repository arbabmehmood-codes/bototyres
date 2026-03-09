from django.shortcuts import render
from .models import CEOVision, TeamMember, WelfareAssociation


def index(request):
    """About Us page view"""
    # Get active CEO Vision (should only be one active)
    ceo_vision = CEOVision.objects.filter(is_active=True).first()
    
    # Get active team members ordered by display order
    team_members = TeamMember.objects.filter(is_active=True).order_by('order', 'name')[:4]
    
    # Get active welfare associations ordered by display order
    welfare_associations = WelfareAssociation.objects.filter(is_active=True).order_by('order', 'name')[:4]
    
    context = {
        'ceo_vision': ceo_vision,
        'team_members': team_members,
        'welfare_associations': welfare_associations,
    }
    
    return render(request, 'about/about.html', context)
