import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.member_group import MemberGroup
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.organization.adapter.outbound.relational_db.repositories.member_group_repository import (
    MemberGroupRepository,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_member_repository import (
    OrganizationMemberRepository,
)


def _member(organization: Organization, email: str) -> OrganizationMember:
    user = User.objects.create_user(email=email, password="secret-pass")
    return OrganizationMember.objects.create(organization=organization, user=user)


@pytest.mark.django_db
def test_adds_ignores_duplicates_and_removes_members() -> None:
    acme = Organization.objects.create(name="Acme")
    group = MemberGroup.objects.create(organization=acme, name="Zespół")
    jan, ola, ewa = (_member(acme, f"{name}@example.com") for name in ("jan", "ola", "ewa"))
    repository = MemberGroupRepository()

    assert repository.add_members(group.pk, frozenset({jan.pk, ola.pk})) == {jan.pk, ola.pk}
    assert repository.add_members(group.pk, frozenset({ola.pk, ewa.pk})) == {ewa.pk}
    assert repository.get_member_ids(group.pk) == {jan.pk, ola.pk, ewa.pk}
    assert repository.get_member_ids(group.pk, among=frozenset({jan.pk, 999_999})) == {jan.pk}

    assert repository.remove_members(group.pk, frozenset({jan.pk, 999_999})) == {jan.pk}
    assert repository.get_member_ids(group.pk) == {ola.pk, ewa.pk}


@pytest.mark.django_db
def test_reads_many_members_of_one_organization() -> None:
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    jan = _member(acme, "jan@example.com")
    foreign = _member(other, "obcy@example.com")

    members = OrganizationMemberRepository().get_by_ids(acme.pk, frozenset({jan.pk, foreign.pk, 999_999}))

    assert [member.id for member in members] == [jan.pk]
