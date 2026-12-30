from django.db import models
from django.db.models import F, Q

from app.project.core.domain.enums.status_category import StatusCategory
from app.shared.adapter.outbound.relational_db.enums import enum_choices, enum_values


class Task(models.Model):
    """
    Represents a task of a project. A task created from a funding's templates points at
    ``project_funding``, which tells which funding it belongs to.

    ``project_funding`` must belong to the task's project; besides the ORM foreign key it is
    guarded by the composite foreign key (project_funding_id, project_id) added in a RunSQL
    migration.
    """

    # Priority = Priority

    project = models.ForeignKey(
        "app.Project",
        on_delete=models.PROTECT,
        related_name="tasks",
        db_index=False,
    )
    project_funding = models.ForeignKey(
        "app.ProjectFunding",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="tasks",
    )
    milestone = models.ForeignKey(
        "app.Milestone",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="subtasks",
    )
    template = models.ForeignKey(
        "app.TaskTemplate",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
    )
    status = models.ForeignKey(
        "app.TaskStatus",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="tasks",
    )
    # Kept on the task too, so a task without a status still has its place on the Kanban board.
    status_category = models.CharField(
        max_length=12,
        choices=enum_choices(StatusCategory),
        default=StatusCategory.TODO.value,
    )
    previous_status_name = models.CharField(max_length=60, blank=True, default="")
    group = models.ForeignKey(
        "app.MemberGroup",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tasks",
    )

    created_by = models.ForeignKey(
        "app.OrganizationMember",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="tasks_created",
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    # TODO Przymyśleć priorytety - enum nie może być w tym miejscu skoro ma być to ustawiane w settingsach
    priority = models.SmallIntegerField(
        # choices=Priority.choices, default=Priority.MEDIUM
    )
    start_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    est_hours = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "app"
        db_table = "task"
        constraints = [
            # models.CheckConstraint(
            #     condition=Q(
            #         priority__gte=Priority.LOWEST, priority__lte=Priority.HIGHEST
            #     ),
            #     name="task_priority_range",
            # ),
            models.CheckConstraint(
                condition=(
                    Q(start_date__isnull=True) | Q(due_date__isnull=True) | Q(due_date__gte=F("start_date"))
                ),
                name="task_dates_ok",
            ),
            models.CheckConstraint(
                condition=Q(status_category__in=enum_values(StatusCategory)),
                name="task_status_category_ok",
            ),
            models.CheckConstraint(
                condition=Q(est_hours__isnull=True) | Q(est_hours__gt=0),
                name="task_est_hours_positive",
            ),
            models.UniqueConstraint(
                fields=["project_funding", "template"],
                condition=Q(project_funding__isnull=False, template__isnull=False),
                name="task_template_once_per_project_funding",
            ),
        ]
        indexes = [
            models.Index(fields=["project", "status", "-priority"], name="task_project_status_ix"),
            models.Index(fields=["due_date"], name="task_due_ix"),
        ]

    def __str__(self) -> str:
        return self.title
