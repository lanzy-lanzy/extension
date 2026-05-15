from django import forms
from .models import ExtensionRecord, NarrativeReport


class ExtensionRecordForm(forms.ModelForm):
    class Meta:
        model = ExtensionRecord
        fields = ['proposal', 'title', 'extension_type', 'team_members', 
                  'partner_community', 'location', 'status', 'start_date', 'end_date',
                  'beneficiary_count', 'description', 'output_documents', 'photos']
        widgets = {
            'proposal': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'extension_type': forms.Select(attrs={'class': 'form-select'}),
            'team_members': forms.SelectMultiple(attrs={'class': 'form-select', 'size': 5}),
            'partner_community': forms.TextInput(attrs={'class': 'form-control'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'beneficiary_count': forms.NumberInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'output_documents': forms.FileInput(attrs={'class': 'form-control'}),
            'photos': forms.FileInput(attrs={'class': 'form-control'}),
        }


class NarrativeReportForm(forms.ModelForm):
    required_css_class = 'required'

    class Meta:
        model = NarrativeReport
        fields = [
            'quarter',
            'report_year',
            'reporting_period_start',
            'reporting_period_end',
            'activities_conducted',
            'beneficiaries_reached',
            'outcomes_achieved',
            'challenges_encountered',
            'next_quarter_plans',
            'narrative',
            'report_file',
        ]
        widgets = {
            'quarter': forms.Select(attrs={'class': 'form-select'}),
            'report_year': forms.NumberInput(attrs={'class': 'form-control', 'min': '2000', 'max': '2100'}),
            'reporting_period_start': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'reporting_period_end': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'activities_conducted': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Summarize the extension activities conducted this quarter.'}),
            'beneficiaries_reached': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'outcomes_achieved': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe concrete outputs, results, or outcomes achieved.'}),
            'challenges_encountered': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'List implementation issues, constraints, or risks encountered.'}),
            'next_quarter_plans': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe follow-up activities and targets for the next quarter.'}),
            'narrative': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Optional additional narrative or remarks.'}),
            'report_file': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'report_year': 'Year',
            'reporting_period_start': 'Reporting Period Start',
            'reporting_period_end': 'Reporting Period End',
            'activities_conducted': 'Activities Conducted',
            'beneficiaries_reached': 'Beneficiaries Reached',
            'outcomes_achieved': 'Outcomes Achieved',
            'challenges_encountered': 'Challenges Encountered',
            'next_quarter_plans': 'Next Quarter Plans',
            'narrative': 'Additional Narrative',
        }
        help_texts = {
            'narrative': 'Optional supporting context beyond the structured quarterly fields.',
        }

    def __init__(self, *args, extension_record=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.extension_record = extension_record
        required_fields = [
            'quarter',
            'report_year',
            'reporting_period_start',
            'reporting_period_end',
            'activities_conducted',
            'beneficiaries_reached',
            'outcomes_achieved',
            'next_quarter_plans',
        ]
        for field_name in required_fields:
            self.fields[field_name].required = True
        self.fields['challenges_encountered'].required = False
        self.fields['narrative'].required = False
        self.fields['report_file'].required = False

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('reporting_period_start')
        end = cleaned_data.get('reporting_period_end')
        quarter = cleaned_data.get('quarter')
        report_year = cleaned_data.get('report_year')

        if start and end and end < start:
            self.add_error('reporting_period_end', 'Reporting period end cannot be before the start date.')

        if self.extension_record and quarter and report_year:
            existing = NarrativeReport.objects.filter(
                extension_record=self.extension_record,
                quarter=quarter,
                report_year=report_year,
            )
            if self.instance and self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            if existing.exists():
                self.add_error('quarter', 'A report for this extension activity, quarter, and year already exists.')

        return cleaned_data
