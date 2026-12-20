from datetime import date

import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.project.adapter.outbound.relational_db.models.project import Project
from app.project.adapter.outbound.relational_db.repositories.project_repository import (
    ProjectRepository,
)
from app.project.core.domain.entities.project import Project as ProjectEntity
from app.project.core.domain.enums.project_status import ProjectStatus


@pytest.mark.django_db
def test_returns_organization_projects_ordered_by_name_then_id() -> None:
    organization = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    user = User.objects.create_user(email="owner@example.com", password="secret-pass")
    owner = OrganizationMember.objects.create(organization=organization, user=user)
    other_owner = OrganizationMember.objects.create(organization=other, user=user)
    Project.objects.create(organization=organization, owner=owner, name="C")
    first_alpha = Project.objects.create(
        organization=organization, owner=owner, name="A", description="first"
    )
    bravo = Project.objects.create(
        organization=organization,
        owner=owner,
        name="B",
        status=ProjectStatus.ACTIVE,
        start_date=date(2026, 2, 1),
        end_date=date(2026, 3, 1),
    )
    second_alpha = Project.objects.create(
        organization=organization, owner=owner, name="A", description="second"
    )
    Project.objects.create(organization=other, owner=other_owner, name="A")
    repository = ProjectRepository()

    first = repository.get_project_page_for_organization(organization.pk, limit=1, offset=0)
    page = repository.get_project_page_for_organization(organization.pk, limit=2, offset=1)

    assert first.total == 4
    assert first.items[0].id == first_alpha.pk
    assert page.total == 4
    assert [(item.id, item.name) for item in page.items] == [
        (second_alpha.pk, "A"),
        (bravo.pk, "B"),
    ]
    assert page.items[0].description == "second"
    assert page.items[1].status is ProjectStatus.ACTIVE
    assert page.items[1].start_date == date(2026, 2, 1)
    assert page.items[1].end_date == date(2026, 3, 1)
    assert page.items[1].owner_id == owner.pk


@pytest.mark.django_db
def test_creates_project() -> None:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="owner@example.com", password="secret-pass")
    owner = OrganizationMember.objects.create(organization=organization, user=user)

    created = ProjectRepository().create_obj(
        ProjectEntity(
            id=None,
            organization_id=organization.pk,
            owner_id=owner.pk,
            name="  Alpha  ",
            status=ProjectStatus.ACTIVE,
            description="Opis",
            start_date=date(2026, 2, 1),
            end_date=date(2026, 3, 1),
        )
    )

    assert created.id is not None
    assert created.name == "Alpha"
    stored = Project.objects.get(pk=created.id)
    assert stored.organization_id == organization.pk
    assert stored.owner_id == owner.pk
    assert stored.name == "Alpha"
    assert stored.status == ProjectStatus.ACTIVE
    assert stored.description == "Opis"
    assert stored.start_date == date(2026, 2, 1)
    assert stored.end_date == date(2026, 3, 1)
