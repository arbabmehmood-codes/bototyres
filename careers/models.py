from django.db import models
from django.utils import timezone


class Job(models.Model):
    """Job posting model"""
    JOB_TYPE_CHOICES = [
        ('full-time', 'Full Time'),
        ('part-time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    requirements = models.TextField(help_text="Job requirements and qualifications")
    location = models.CharField(max_length=200)
    department = models.CharField(max_length=200)
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full-time')
    salary_range = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., $50,000 - $70,000")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Job'
        verbose_name_plural = 'Jobs'
    
    def __str__(self):
        return f"{self.title} - {self.location}"


class JobApplication(models.Model):
    """Job application model"""
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True, null=True)
    cover_letter = models.TextField()
    cv = models.FileField(upload_to='careers/cvs/', help_text="Upload CV (PDF or Word document)")
    created_at = models.DateTimeField(auto_now_add=True)
    is_reviewed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Job Application'
        verbose_name_plural = 'Job Applications'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.job.title}"


class CVSubmission(models.Model):
    """General CV submission for future opportunities"""
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField(blank=True, null=True)
    department = models.CharField(max_length=200, help_text="Department of interest")
    cv = models.FileField(upload_to='careers/cvs/', help_text="Upload CV (PDF or Word document)")
    created_at = models.DateTimeField(auto_now_add=True)
    is_reviewed = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'CV Submission'
        verbose_name_plural = 'CV Submissions'
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.department}"
