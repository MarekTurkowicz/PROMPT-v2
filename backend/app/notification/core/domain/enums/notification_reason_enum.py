from enum import StrEnum


class NotificationReasonEnum(StrEnum):
    ACTIVITY = "activity"
    MENTION = "mention"
    REMINDER = "reminder"
    MANUAL_REMINDER = "manual_reminder"
