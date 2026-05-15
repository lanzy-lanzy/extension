from django.contrib import admin
from .models import Proposal, ProposalTrackingEvent


@admin.register(Proposal)
class ProposalAdmin(admin.ModelAdmin):
    list_display = ('title', 'faculty_author', 'proposal_type', 'status', 'date_submitted')
    list_filter = ('status', 'proposal_type', 'date_submitted')
    search_fields = ('title', 'abstract', 'faculty_author__username')
    date_hierarchy = 'date_submitted'
    readonly_fields = ('date_submitted', 'date_updated')
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'abstract', 'full_description', 'proposal_type')
        }),
        ('Researchers / Proponents', {
            'fields': ('faculty_author', 'research_staff')
        }),
        ('Documents', {
            'fields': ('proposal_document', 'budget_pdf', 'supporting_image')
        }),
        ('Review', {
            'fields': ('status', 'recommended_by', 'recommendation_notes', 'recommended_at', 'reviewed_by', 'review_notes', 'reviewed_at')
        }),
        ('Project Progress', {
            'fields': ('project_progress_status', 'date_started', 'date_completed')
        }),
        ('Project Files', {
            'fields': ('progress_report', 'abstract_document', 'certificate_of_appearance', 'certificate_of_participation', 'conference_proceedings', 'full_paper', 'certificate_of_publication')
        }),
        ('Timestamps', {
            'fields': ('date_submitted', 'date_updated'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ProposalTrackingEvent)
class ProposalTrackingEventAdmin(admin.ModelAdmin):
    list_display = ('proposal', 'event_type', 'status', 'actor', 'created_at')
    list_filter = ('event_type', 'status', 'created_at')
    search_fields = ('proposal__title', 'title', 'description', 'actor__username')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
