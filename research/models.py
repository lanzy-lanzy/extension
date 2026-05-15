import re

from django.conf import settings
from django.db import models

from proposals.models import Proposal


class ResearchStatus(models.TextChoices):
    ONGOING = 'ONGOING', 'Ongoing'
    COMPLETED = 'COMPLETED', 'Completed'
    SUSPENDED = 'SUSPENDED', 'Suspended'
    PUBLISHED = 'PUBLISHED', 'Published'


class ResearchRecord(models.Model):
    proposal = models.ForeignKey(
        Proposal,
        on_delete=models.CASCADE,
        related_name='research_records'
    )
    lead_researcher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='research_lead'
    )
    co_researchers = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='research_coauthored',
        blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=ResearchStatus.choices,
        default=ResearchStatus.ONGOING
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    funding_source = models.CharField(max_length=255, blank=True)
    funding_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    output_description = models.TextField(blank=True)
    publication_link = models.URLField(blank=True)
    publication_year = models.PositiveIntegerField(
        null=True, 
        blank=True, 
        help_text="The year this research was officially published"
    )
    citation_count = models.PositiveIntegerField(
        default=0, 
        help_text="Number of times this research has been cited"
    )
    citations_list = models.TextField(
        blank=True, 
        help_text="List of sources that cited this research (APA/MLA format)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-start_date']
        verbose_name = 'Research Record'
        verbose_name_plural = 'Research Records'

    def __str__(self):
        return f"Research: {self.proposal.title}"

    @staticmethod
    def _display_name(user):
        return user.get_full_name() or user.username

    @staticmethod
    def _split_recorded_names(value):
        return [
            name.strip()
            for name in re.split(r'[;\n]+', value or '')
            if name.strip()
        ]

    @property
    def researcher_names(self):
        names = []
        seen = set()

        def add_name(name):
            normalized = (name or '').strip()
            key = normalized.lower()
            if normalized and key not in seen:
                names.append(normalized)
                seen.add(key)

        add_name(self._display_name(self.lead_researcher))
        for user in self.co_researchers.all():
            add_name(self._display_name(user))
        for name in self._split_recorded_names(self.proposal.researchers):
            add_name(name)
        for name in self._split_recorded_names(self.proposal.authors):
            add_name(name)
        add_name(self._display_name(self.proposal.faculty_author))

        return names

    @property
    def budget_items(self):
        items = []
        if self.funding_amount is not None:
            items.append(f"Research funding: PHP {self.funding_amount:,.2f}")
        if self.funding_source:
            items.append(f"Funding source: {self.funding_source}")
        if self.proposal.amount_funded is not None:
            items.append(f"Proposal budget: PHP {self.proposal.amount_funded:,.2f}")
        if self.proposal.funded_by:
            items.append(f"Funded by: {self.proposal.funded_by}")
        if self.proposal.funded is not None:
            status = 'Funded' if self.proposal.funded else 'Not funded'
            items.append(f"Funding status: {status}")
        return items
