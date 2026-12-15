from django.db import models
from django.db.models import Q

from app.notification.core.domain.enums.notification_reason_enum import NotificationReasonEnum
from app.shared.adapter.outbound.relational_db.enums import enum_choices, enum_values


class Notification(models.Model):
    """
    Represents one organization member's notification about an activity log entry.
    ``content`` (PostgreSQL jsonb) holds title, body and link. ``seen_at`` clears the bell,
    ``read_at`` marks the item as handled. Retention deletes every notification older than 180 days.
    """

    Reason = NotificationReasonEnum

    activity_log_entry = models.ForeignKey(
        "app.ActivityLog",
        on_delete=models.CASCADE,
        related_name="notifications",
        db_column="activity_id",
    )
    recipient = models.ForeignKey(
        "app.OrganizationMember",
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    reason = models.CharField(max_length=40, choices=enum_choices(Reason))
    content = models.JSONField(default=dict, blank=True)
    seen_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "app"
        db_table = "notification"
        ordering = ["-created_at", "-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["activity_log_entry", "recipient"],
                name="notification_activity_recipient_unique",
            ),
            models.CheckConstraint(
                condition=Q(reason__in=enum_values(NotificationReasonEnum)),
                name="notification_reason_valid",
            ),
        ]
        indexes = [
            models.Index(
                fields=["recipient"],
                condition=Q(seen_at__isnull=True),
                name="notification_unseen_ix",
            ),
            models.Index(
                fields=["recipient"],
                condition=Q(read_at__isnull=True),
                name="notification_unread_ix",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.recipient}: {self.content.get('title') or self.reason}"
