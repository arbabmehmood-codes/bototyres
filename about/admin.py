from django.contrib import admin
from .models import CEOVision, TeamMember, WelfareAssociation


@admin.register(CEOVision)
class CEOVisionAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description')
    fieldsets = (
        ('Content', {
            'fields': ('title', 'description', 'image')
        }),
        ('Settings', {
            'fields': ('is_active',)
        }),
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'position', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'position')
    list_editable = ('order', 'is_active')
    fieldsets = (
        ('Member Information', {
            'fields': ('name', 'position', 'image')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
    )


@admin.register(WelfareAssociation)
class WelfareAssociationAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name',)
    list_editable = ('order', 'is_active')
    fieldsets = (
        ('Association Information', {
            'fields': ('name', 'image')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
    )
