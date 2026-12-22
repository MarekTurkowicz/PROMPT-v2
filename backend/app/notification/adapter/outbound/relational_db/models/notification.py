from django.db import models
from django.db.models import Q


class Notification(models.Model):
    """
    Represents one organization member's notification about an activity log entry. The entry
    says who did what and when; deleting it deletes its notifications. ``content`` (PostgreSQL
    jsonb) holds the parameters of the frontend message template. ``seen_at`` clears the bell,
    ``read_at`` marks the item as read.
    """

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

    content = models.JSONField(default=dict, blank=True)
    seen_at = models.DateTimeField(null=True, blank=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        app_label = "app"
        db_table = "notification"
        ordering = ["-id"]
        constraints = [
            models.UniqueConstraint(
                fields=["activity_log_entry", "recipient"],
                name="notification_activity_recipient_unique",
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
        return f"{self.recipient}: {self.activity_log_entry_id}"
