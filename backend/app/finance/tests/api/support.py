from typing import Any

from app.shared.core.ports.api.actor import Actor

ORGANIZATION_FUNDINGS_URL = "/api/finance/organizations/4/fundings/"
FUNDING_URL = "/api/finance/organizations/4/fundings/8/"
TASK_TEMPLATES_URL = "/api/finance/organizations/4/fundings/8/templates/"
TASK_TEMPLATE_URL = "/api/finance/organizations/4/fundings/8/templates/5/"


class UseCaseFake:
    """Stands in for any inbound port: records the call and returns or raises what the test set."""

    def __init__(self) -> None:
        self.result: Any = None
        self.error: Exception | None = None
        self.actor: Actor | None = None
        self.argument: Any = None

    def execute(self, actor: Actor, argument: Any) -> Any:
        self.actor = actor
        self.argument = argument
        if self.error is not None:
            raise self.error
        return self.result
