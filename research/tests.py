from datetime import date

from django.test import TestCase
from django.urls import reverse

from proposals.models import Proposal, ProposalStatus, ProposalType
from users.models import CustomUser, UserRole

from .models import ResearchRecord, ResearchStatus


class ResearchRecordListTests(TestCase):
    def setUp(self):
        self.faculty = CustomUser.objects.create_user(
            username='faculty',
            password='password',
            role=UserRole.FACULTY,
            first_name='Faye',
            last_name='Author',
        )
        self.lead = CustomUser.objects.create_user(
            username='lead',
            password='password',
            role=UserRole.RESEARCH_EXTENSION_STAFF,
            first_name='Lena',
            last_name='Lead',
        )
        self.co_researcher = CustomUser.objects.create_user(
            username='co',
            password='password',
            role=UserRole.FACULTY,
            first_name='Carlo',
            last_name='Co',
        )
        self.proposal = Proposal.objects.create(
            title='Mangrove Water Quality Study',
            abstract='Research proposal abstract',
            full_description='Research proposal description',
            proposal_type=ProposalType.RESEARCH,
            faculty_author=self.faculty,
            status=ProposalStatus.APPROVED,
            researchers='Dr. Ada Santos; Prof. Nilo Cruz',
            authors='Ana Bell Valdez; John P. Yular',
            funded=True,
            funded_by='CHED',
            amount_funded=75000,
        )
        self.record = ResearchRecord.objects.create(
            proposal=self.proposal,
            lead_researcher=self.lead,
            status=ResearchStatus.ONGOING,
            start_date=date(2026, 1, 15),
            funding_source='College Fund',
            funding_amount=25000,
        )
        self.record.co_researchers.add(self.co_researcher)

    def test_researcher_names_include_record_users_and_proposal_names(self):
        self.assertEqual(
            self.record.researcher_names,
            [
                'Lena Lead',
                'Carlo Co',
                'Dr. Ada Santos',
                'Prof. Nilo Cruz',
                'Ana Bell Valdez',
                'John P. Yular',
                'Faye Author',
            ],
        )

    def test_research_list_displays_researchers_column_and_budget_information(self):
        self.client.login(username='lead', password='password')

        response = self.client.get(reverse('research_list'))

        self.assertContains(response, 'Researchers')
        self.assertNotContains(response, 'Lead Researcher')
        self.assertContains(response, 'Lena Lead')
        self.assertContains(response, 'Carlo Co')
        self.assertContains(response, 'Dr. Ada Santos')
        self.assertContains(response, 'Ana Bell Valdez')
        self.assertContains(response, 'Research funding: PHP 25,000.00')
        self.assertContains(response, 'Proposal budget: PHP 75,000.00')
        self.assertContains(response, 'Funded by: CHED')
