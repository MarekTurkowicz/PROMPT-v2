import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_member_repository import (
    OrganizationMemberRepository,
)

pytestmark = pytest.mark.django_db


def test_finds_the_member_of_a_user_in_the_organization() -> None:
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    user = User.objects.create_user(email="anna@example.com", password="secret")
    membership = OrganizationMember.objects.create(organization=acme, user=user)
    repository = OrganizationMemberRepository()

    found = repository.get_member_by_user_id(int(acme.pk), int(user.pk))

    assert found is not None
    assert (found.id, found.user_id, found.organization_id) == (membership.pk, user.pk, acme.pk)
    assert repository.get_member_by_user_id(int(other.pk), int(user.pk)) is None
