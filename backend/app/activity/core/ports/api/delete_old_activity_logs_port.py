from datetime import datetime
from typing import Protocol


class DeleteOldActivityLogsPort(Protocol):
    def delete_expired(self, now: datetime) -> int: ...
