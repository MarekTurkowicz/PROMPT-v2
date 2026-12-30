"""In-memory fakes of the ports the finance use cases need; one copy, so a new port method is added once."""

from dataclasses import replace

from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.finance.core.domain.entities.funding import Funding
from app.finance.core.domain.entities.task_template import TaskTemplate
from app.organization.core.domain.entities.organization import Organization
from app.shared.core.domain.entity_list_page import EntityListPage

CREATED_FUNDING_ID = 8
CREATED_TEMPLATE_ID = 21


class OrganizationRepositoryFake:
    def __init__(self, organization: Organization | None = None) -> None:
        self.organization = organization

    def get_all_ids(self) -> list[int]:
        raise AssertionError

    def exists_by_tax_id(self, tax_id: str) -> bool:
        raise AssertionError

    def get_by_id(self, organization_id: int) -> Organization | None:
        organization = self.organization
        if organization is None or organization.id != organization_id:
            return None
        return organization

    def create_obj(self, organization_entity: Organization) -> Organization:
        raise AssertionError

    def update_obj(self, organization_entity: Organization, fields: frozenset[str]) -> Organization:
        raise AssertionError


class FundingRepositoryFake:
    """Keeps fundings and templates in memory and records every write, so tests can check what was saved."""

    def __init__(self) -> None:
        self.fundings: dict[int, Funding] = {}
        self.templates: list[TaskTemplate] = []
        self.attached_ids: frozenset[int] = frozenset()
        self.page = EntityListPage[Funding](items=(), total=0)
        self.page_calls: list[tuple[int, int, int]] = []
        self.created: list[Funding] = []
        self.updated: list[Funding] = []
        self.updated_many: list[tuple[Funding, ...]] = []
        self.updated_fields: list[tuple[str, ...]] = []
        self.deleted_many: list[tuple[int, ...]] = []
        self.created_templates: list[TaskTemplate] = []
        self.updated_templates: list[tuple[TaskTemplate, ...]] = []
        self.updated_template_fields: list[tuple[str, ...]] = []
        self.template_ids_deleted_in_parallel: frozenset[int] = frozenset()
        self.deleted_templates: list[tuple[int, tuple[int, ...]]] = []

    def add(self, *fundings: Funding) -> None:
        for funding in fundings:
            assert funding.id is not None
            self.fundings[funding.id] = funding

    def get_funding_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Funding]:
        self.page_calls.append((organization_id, limit, offset))
        return self.page

    def get_by_id(self, funding_id: int) -> Funding | None:
        return self.fundings.get(funding_id)

    def get_by_ids(self, funding_ids: tuple[int, ...]) -> tuple[Funding, ...]:
        return tuple(
            self.fundings[funding_id] for funding_id in sorted(set(funding_ids) & set(self.fundings))
        )

    def get_attached_funding_ids(self, funding_ids: tuple[int, ...]) -> frozenset[int]:
        return self.attached_ids & frozenset(funding_ids)

    def create_obj(self, funding_entity: Funding) -> Funding:
        self.created.append(funding_entity)
        return replace(funding_entity, id=CREATED_FUNDING_ID)

    def update_obj(self, funding_entity: Funding, fields: tuple[str, ...]) -> Funding:
        self.updated.append(funding_entity)
        self.updated_fields.append(fields)
        return funding_entity

    def update_many(self, funding_entities: tuple[Funding, ...], fields: tuple[str, ...]) -> None:
        self.updated_many.append(funding_entities)
        self.updated_fields.append(fields)

    def delete_many(self, funding_ids: tuple[int, ...]) -> None:
        self.deleted_many.append(funding_ids)

    def get_task_template_list(self, funding_id: int) -> tuple[TaskTemplate, ...]:
        return tuple(template for template in self.templates if template.funding_id == funding_id)

    def create_task_template(self, template_entity: TaskTemplate) -> TaskTemplate:
        self.created_templates.append(template_entity)
        return replace(template_entity, id=CREATED_TEMPLATE_ID)

    def get_task_templates_by_ids(
        self, funding_id: int, task_template_ids: tuple[int, ...]
    ) -> tuple[TaskTemplate, ...]:
        found = (t for t in self.templates if t.funding_id == funding_id and t.id in task_template_ids)
        return tuple(sorted(found, key=lambda template: template.id or 0))

    def update_task_templates(
        self, template_entities: tuple[TaskTemplate, ...], fields: tuple[str, ...]
    ) -> None:
        self.updated_templates.append(template_entities)
        self.updated_template_fields.append(fields)
        saved = {template.id: template for template in template_entities}
        self.templates = [
            saved.get(template.id, template)
            for template in self.templates
            if template.id not in self.template_ids_deleted_in_parallel
        ]

    def delete_task_templates(self, funding_id: int, task_template_ids: tuple[int, ...]) -> None:
        self.deleted_templates.append((funding_id, task_template_ids))


class AccessRepositoryFake:
    def __init__(self, access: OrganizationAccess) -> None:
        self.access = access

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess:
        return self.access
