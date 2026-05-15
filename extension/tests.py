from datetime import date

from django.test import TestCase
from django.urls import reverse

from proposals.models import Proposal, ProposalStatus, ProposalType
from users.models import CustomUser, UserRole

from .forms import NarrativeReportForm
from .models import ExtensionRecord, ExtensionStatus, NarrativeReport, ReportQuarter


class QuarterlyNarrativeReportTests(TestCase):
    def setUp(self):
        self.admin = CustomUser.objects.create_user(
            username='admin',
            password='password',
            role=UserRole.ADMIN,
        )
        self.faculty = CustomUser.objects.create_user(
            username='faculty',
            password='password',
            role=UserRole.FACULTY,
        )
        self.other_faculty = CustomUser.objects.create_user(
            username='other-faculty',
            password='password',
            role=UserRole.FACULTY,
        )
        self.staff = CustomUser.objects.create_user(
            username='extension-staff',
            password='password',
            role=UserRole.RESEARCH_EXTENSION_STAFF,
        )
        self.re_staff = CustomUser.objects.create_user(
            username='re-staff',
            password='password',
            role=UserRole.RESEARCH_EXTENSION_STAFF,
        )
        self.proposal = Proposal.objects.create(
            title='Community Garden Extension',
            abstract='Extension proposal abstract',
            full_description='Extension proposal description',
            proposal_type=ProposalType.EXTENSION,
            faculty_author=self.faculty,
            status=ProposalStatus.APPROVED,
        )
        self.record = ExtensionRecord.objects.create(
            proposal=self.proposal,
            title='Community Garden Training',
            coordinator=self.staff,
            location='Barangay Uno',
            status=ExtensionStatus.ONGOING,
            start_date=date(2026, 1, 10),
            beneficiary_count=35,
        )
        self.record.team_members.add(self.faculty)

    def report_payload(self, **overrides):
        payload = {
            'quarter': ReportQuarter.Q1,
            'report_year': 2026,
            'reporting_period_start': '2026-01-01',
            'reporting_period_end': '2026-03-31',
            'activities_conducted': 'Conducted garden planning and seedling distribution.',
            'beneficiaries_reached': 35,
            'outcomes_achieved': 'Households started vegetable plots.',
            'challenges_encountered': 'Water supply interruptions.',
            'next_quarter_plans': 'Conduct monitoring and pest management training.',
            'narrative': 'Additional context for Q1.',
        }
        payload.update(overrides)
        return payload

    def test_structured_report_form_rejects_duplicate_quarter(self):
        NarrativeReport.objects.create(
            extension_record=self.record,
            quarter=ReportQuarter.Q1,
            report_year=2026,
            activities_conducted='Existing report',
            beneficiaries_reached=10,
            outcomes_achieved='Existing outcomes',
            next_quarter_plans='Existing plans',
            submitted_by=self.staff,
        )

        form = NarrativeReportForm(data=self.report_payload(), extension_record=self.record)

        self.assertFalse(form.is_valid())
        self.assertIn('quarter', form.errors)

    def test_coordinator_can_submit_structured_quarterly_report(self):
        self.client.login(username='extension-staff', password='password')

        response = self.client.post(
            reverse('add_extension_report', args=[self.record.pk]),
            self.report_payload(),
        )

        self.assertRedirects(response, reverse('extension_detail', args=[self.record.pk]))
        report = NarrativeReport.objects.get(extension_record=self.record)
        self.assertEqual(report.activities_conducted, 'Conducted garden planning and seedling distribution.')
        self.assertEqual(report.beneficiaries_reached, 35)
        self.assertEqual(report.reporting_period_display, 'Jan 01, 2026 - Mar 31, 2026')

    def test_re_staff_can_submit_report_for_accessible_extension_activity(self):
        self.client.login(username='re-staff', password='password')

        detail_response = self.client.get(reverse('extension_detail', args=[self.record.pk]))
        self.assertContains(detail_response, 'Submit Follow-up Report')

        response = self.client.post(
            reverse('add_extension_report', args=[self.record.pk]),
            self.report_payload(quarter=ReportQuarter.Q2),
        )

        self.assertRedirects(response, reverse('extension_detail', args=[self.record.pk]))
        report = NarrativeReport.objects.get(extension_record=self.record, quarter=ReportQuarter.Q2)
        self.assertEqual(report.submitted_by, self.re_staff)
        self.assertEqual(report.outcomes_achieved, 'Households started vegetable plots.')

    def test_report_pdf_requires_access_and_returns_pdf(self):
        report = NarrativeReport.objects.create(
            extension_record=self.record,
            quarter=ReportQuarter.Q1,
            report_year=2026,
            reporting_period_start=date(2026, 1, 1),
            reporting_period_end=date(2026, 3, 31),
            activities_conducted='Conducted garden planning.',
            beneficiaries_reached=35,
            outcomes_achieved='Vegetable plots started.',
            next_quarter_plans='Monitoring visits.',
            submitted_by=self.staff,
        )

        self.client.login(username='other-faculty', password='password')
        denied = self.client.get(reverse('narrative_report_pdf', args=[report.pk]))
        self.assertEqual(denied.status_code, 302)

        self.client.logout()
        self.client.login(username='faculty', password='password')
        response = self.client.get(reverse('narrative_report_pdf', args=[report.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'application/pdf')
        self.assertTrue(response.content.startswith(b'%PDF'))

    def test_quarterly_reports_list_is_scoped_to_accessible_reports(self):
        visible = NarrativeReport.objects.create(
            extension_record=self.record,
            quarter=ReportQuarter.Q1,
            report_year=2026,
            activities_conducted='Visible report activities.',
            beneficiaries_reached=35,
            outcomes_achieved='Visible outcomes.',
            next_quarter_plans='Visible plans.',
            submitted_by=self.staff,
        )
        other_proposal = Proposal.objects.create(
            title='Other Extension Proposal',
            abstract='Other abstract',
            full_description='Other description',
            proposal_type=ProposalType.EXTENSION,
            faculty_author=self.other_faculty,
            status=ProposalStatus.APPROVED,
        )
        other_record = ExtensionRecord.objects.create(
            proposal=other_proposal,
            title='Hidden Extension Activity',
            coordinator=self.other_faculty,
            location='Other Barangay',
            status=ExtensionStatus.ONGOING,
            start_date=date(2026, 2, 1),
        )
        NarrativeReport.objects.create(
            extension_record=other_record,
            quarter=ReportQuarter.Q1,
            report_year=2026,
            activities_conducted='Hidden report activities.',
            beneficiaries_reached=5,
            outcomes_achieved='Hidden outcomes.',
            next_quarter_plans='Hidden plans.',
            submitted_by=self.other_faculty,
        )

        self.client.login(username='faculty', password='password')
        response = self.client.get(reverse('quarterly_reports'))

        self.assertContains(response, visible.activities_conducted)
        self.assertContains(response, 'Export PDF')
        self.assertNotContains(response, 'Hidden Extension Activity')
