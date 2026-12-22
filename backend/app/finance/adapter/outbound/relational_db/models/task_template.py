from django.db import models
from django.db.models import Q

from app.project.core.domain.enums.status_category import StatusCategory
from app.shared.adapter.outbound.relational_db.enums import enum_choices, enum_values


class TaskTemplate(models.Model):
    """
    Represents a task required by a funding; attaching the funding to a project creates
    one task per template. Every template is mandatory, so there is no flag for it.
    """

    funding = models.ForeignKey(
        "app.Funding",
        on_delete=models.CASCADE,
        related_name="task_templates",
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.ForeignKey(
        "app.TaskStatus",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="task_templates",
    )
    status_category = models.CharField(
        max_length=12,
        choices=enum_choices(StatusCategory),
        default=StatusCategory.TODO.value,
    )
    priority = models.SmallIntegerField(
        # choices=Priority.choices, default=Priority.MEDIUM
    )
    est_hours = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    due_days = models.IntegerField(null=True, blank=True)

    class Meta:
        app_label = "app"
        db_table = "task_template"
        ordering = ["funding", "id"]
        constraints = [
            # models.CheckConstraint(
            #     condition=Q(
            #         priority__gte=Priority.LOWEST,
            #         priority__lte=Priority.HIGHEST,
            #     ),
            #     name="task_template_priority_range",
            # ),
            models.CheckConstraint(
                condition=Q(status_category__in=enum_values(StatusCategory)),
                name="task_template_status_category_ok",
            ),
            models.CheckConstraint(
                condition=Q(est_hours__isnull=True) | Q(est_hours__gt=0),
                name="task_template_est_hours_positive",
            ),
            models.CheckConstraint(
                condition=Q(due_days__isnull=True) | Q(due_days__gte=0),
                name="task_template_due_days_not_negative",
            ),
        ]

    def __str__(self) -> str:
        return f"[{self.funding.name}] {self.title}"
