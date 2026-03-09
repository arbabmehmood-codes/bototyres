from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Job, JobApplication, CVSubmission
from .forms import JobApplicationForm, CVSubmissionForm


def index(request):
    """Careers listing page with job postings and CV submission form"""
    # Get active jobs
    jobs = Job.objects.filter(is_active=True)
    
    # Pagination
    paginator = Paginator(jobs, 9)  # Show 9 jobs per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Handle CV submission form
    cv_form = CVSubmissionForm()
    
    if request.method == 'POST' and 'submit_cv' in request.POST:
        cv_form = CVSubmissionForm(request.POST, request.FILES)
        if cv_form.is_valid():
            cv_form.save()
            messages.success(request, 'Thank you! Your CV has been submitted successfully. We will contact you if there are any suitable opportunities.')
            return redirect('careers:index')
        else:
            messages.error(request, 'Please correct the errors below.')
    
    context = {
        'jobs': page_obj,
        'page_obj': page_obj,
        'cv_form': cv_form,
    }
    
    return render(request, 'careers/index.html', context)


def job_detail(request, job_id):
    """Job detail page with application form"""
    job = get_object_or_404(Job, id=job_id, is_active=True)
    form = JobApplicationForm()
    
    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.save()
            messages.success(request, 'Thank you! Your application has been submitted successfully. We will review it and get back to you soon.')
            return redirect('careers:job_detail', job_id=job.id)
        else:
            messages.error(request, 'Please correct the errors below.')
    
    context = {
        'job': job,
        'form': form,
    }
    
    return render(request, 'careers/job_detail.html', context)
