from datetime import UTC, datetime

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


def test_finds_the_membership_of_a_user_and_saves_only_the_status() -> None:
    repository = OrganizationMemberRepository()
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    user = User.objects.create_user(email="jan@example.com", password="secret")
    model = OrganizationMember.objects.create(organization=acme, user=user)

    member = repository.get_member_by_user_id(acme.pk, user.pk)
    assert member is not None and member.id == model.pk
    assert repository.get_member_by_user_id(other.pk, user.pk) is None

    OrganizationMember.objects.filter(pk=model.pk).update(phone="555")
    now = datetime(2026, 12, 1, tzinfo=UTC)
    repository.update_status(member.accept_invitation(now))

    model.refresh_from_db()
    assert (model.status, model.joined_at, model.phone) == ("active", now, "555")
