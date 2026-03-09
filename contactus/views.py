from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ContactForm
from .models import ContactInfo

def index(request):
    """Contact us page view with form handling"""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you for contacting us! We will get back to you soon.')
            return redirect('contactus:index')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ContactForm()
    
    contact_info = ContactInfo.get_singleton()
    
    context = {
        'form': form,
        'contact_info': contact_info,
    }
    
    return render(request, 'contactus/index.html', context)
