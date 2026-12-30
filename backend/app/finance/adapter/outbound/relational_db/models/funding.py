from django.db import models
from django.db.models import F, Q

from app.finance.core.domain.enums.funding_type import FundingType
from app.shared.adapter.outbound.relational_db.enums import enum_choices, enum_values
from app.shared.core.domain.constants import CURRENCY_PATTERN

FUNDING_DATES_CONSTRAINT = "funding_dates_ok"


class Funding(models.Model):
    Type = FundingType

    organization = models.ForeignKey(
        "app.Organization",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="fundings",
    )

    type = models.CharField(max_length=40, choices=enum_choices(Type), default=Type.INTERNAL)
    name = models.CharField(max_length=200)
    funder = models.CharField(max_length=200, blank=True)
    program = models.CharField(max_length=200, blank=True)
    agreement_number = models.CharField(max_length=100, blank=True)
    amount_total = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, default="PLN")
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    reporting_deadline = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "app"
        db_table = "funding"
        ordering = ["name", "id"]
        constraints = [
            models.CheckConstraint(condition=Q(type__in=enum_values(FundingType)), name="funding_type_valid"),
            models.CheckConstraint(condition=Q(amount_total__gt=0), name="funding_amount_positive"),
            models.CheckConstraint(
                condition=Q(currency__regex=CURRENCY_PATTERN),
                name="funding_currency_code",
            ),
            models.CheckConstraint(
                condition=(
                    Q(start_date__isnull=True) | Q(end_date__isnull=True) | Q(end_date__gte=F("start_date"))
                ),
                name=FUNDING_DATES_CONSTRAINT,
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_type_display()})"
