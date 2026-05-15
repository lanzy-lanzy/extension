from django.contrib import admin
from .models import ExtensionRecord, NarrativeReport


@admin.register(ExtensionRecord)
class ExtensionRecordAdmin(admin.ModelAdmin):
    list_display = ('title', 'extension_type', 'coordinator', 'status', 'start_date', 'beneficiary_count')
    list_filter = ('status', 'extension_type', 'start_date')
    search_fields = ('title', 'coordinator__username', 'partner_community')
    date_hierarchy = 'start_date'
    filter_horizontal = ('team_members',)


@admin.register(NarrativeReport)
class NarrativeReportAdmin(admin.ModelAdmin):
    list_display = ('extension_record', 'quarter', 'report_year', 'beneficiaries_reached', 'submitted_by', 'date_submitted')
    list_filter = ('quarter', 'report_year', 'date_submitted')
    search_fields = (
        'extension_record__title',
        'activities_conducted',
        'outcomes_achieved',
        'submitted_by__username',
    )
    date_hierarchy = 'date_submitted'
