from django.contrib import admin
from .models import Job, JobApplication, CVSubmission


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'location', 'department', 'job_type', 'is_active', 'created_at']
    list_filter = ['is_active', 'job_type', 'department', 'created_at']
    search_fields = ['title', 'location', 'department', 'description']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Job Information', {
            'fields': ('title', 'description', 'requirements', 'location', 'department', 'job_type', 'salary_range')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'job', 'created_at', 'is_reviewed']
    list_filter = ['is_reviewed', 'created_at', 'job']
    search_fields = ['first_name', 'last_name', 'email', 'job__title']
    list_editable = ['is_reviewed']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Application Information', {
            'fields': ('job', 'first_name', 'last_name', 'email', 'phone', 'address', 'cover_letter', 'cv')
        }),
        ('Status', {
            'fields': ('is_reviewed',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(CVSubmission)
class CVSubmissionAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'email', 'department', 'created_at', 'is_reviewed']
    list_filter = ['is_reviewed', 'department', 'created_at']
    search_fields = ['first_name', 'last_name', 'email', 'department']
    list_editable = ['is_reviewed']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Personal Information', {
            'fields': ('first_name', 'last_name', 'email', 'phone', 'address', 'department', 'cv')
        }),
        ('Status', {
            'fields': ('is_reviewed',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
