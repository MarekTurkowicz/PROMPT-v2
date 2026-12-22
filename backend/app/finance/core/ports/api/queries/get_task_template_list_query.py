from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class GetTaskTemplateListQuery:
    organization_id: int
    funding_id: int
