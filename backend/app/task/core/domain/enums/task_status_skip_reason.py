from enum import StrEnum


class TaskStatusSkipReason(StrEnum):
    STATUS_NOT_FOUND = "status_not_found"
    DEFAULT_STATUS = "default_status"
    NO_OTHER_DEFAULT = "no_other_default"
