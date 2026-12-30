from dataclasses import replace

import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.member_group import (
    MemberGroup as MemberGroupModel,
)
from app.organization.adapter.outbound.relational_db.models.member_group_member import (
    MemberGroupMember,
)
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.organization.adapter.outbound.relational_db.repositories.member_group_repository import (
    MemberGroupRepository,
)
from app.organization.core.domain.entities.member_group import MemberGroup
from app.organization.core.domain.exceptions import (
    GroupHasSubgroupsError,
    GroupNameDuplicationError,
    GroupNotFoundError,
)


@pytest.mark.django_db
def test_create_lists_and_reads_groups_of_one_organization() -> None:
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    repository = MemberGroupRepository()
    it = repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Dział IT"))
    team = repository.create_obj(
        MemberGroup(id=None, organization_id=acme.pk, name="Backend", parent_id=it.id, description="API")
    )
    foreign = repository.create_obj(MemberGroup(id=None, organization_id=other.pk, name="Dział IT"))
    assert it.id is not None and team.id is not None and foreign.id is not None

    assert [g.id for g in repository.get_groups_for_organization(acme.pk)] == [team.id, it.id]
    assert repository.get_by_id(acme.pk, team.id) == team
    assert repository.get_by_id(acme.pk, foreign.id) is None
    assert repository.has_subgroups(it.id)
    assert not repository.has_subgroups(team.id)
    assert repository.exists_by_name(acme.pk, "Backend")
    assert not repository.exists_by_name(acme.pk, "Backend", exclude_group_id=team.id)


@pytest.mark.django_db
def test_a_taken_name_in_the_database_is_a_duplicate() -> None:
    acme = Organization.objects.create(name="Acme")
    repository = MemberGroupRepository()
    repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Dział IT"))
    with pytest.raises(GroupNameDuplicationError):
        repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Dział IT"))


@pytest.mark.django_db
def test_update_of_a_missing_group_is_not_found() -> None:
    acme = Organization.objects.create(name="Acme")
    with pytest.raises(GroupNotFoundError):
        missing = MemberGroup(id=999_999, organization_id=acme.pk, name="X")
        MemberGroupRepository().update_obj(missing, frozenset({"name"}))


@pytest.mark.django_db
def test_update_and_delete_remove_the_memberships() -> None:
    acme = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="jan@example.com", password="secret-pass")
    member = OrganizationMember.objects.create(organization=acme, user=user)
    repository = MemberGroupRepository()
    group = repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Dział IT"))
    assert group.id is not None
    MemberGroupMember.objects.create(group_id=group.id, member=member)

    renamed = repository.update_obj(replace(group, name="IT"), frozenset({"name"}))
    assert MemberGroupModel.objects.get(pk=group.id).name == renamed.name == "IT"

    repository.delete_by_id(group.id)
    assert not MemberGroupModel.objects.filter(pk=group.id).exists()
    assert not MemberGroupMember.objects.filter(group_id=group.id).exists()
    assert OrganizationMember.objects.filter(pk=member.pk).exists()


@pytest.mark.django_db
def test_the_database_refuses_to_delete_a_group_with_subgroups() -> None:
    acme = Organization.objects.create(name="Acme")
    repository = MemberGroupRepository()
    parent = repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Dział IT"))
    assert parent.id is not None
    repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Backend", parent_id=parent.id))
    with pytest.raises(GroupHasSubgroupsError):
        repository.delete_by_id(parent.id)
    assert MemberGroupModel.objects.filter(pk=parent.id).exists()


@pytest.mark.django_db
def test_update_writes_only_the_given_fields() -> None:
    acme = Organization.objects.create(name="Acme")
    repository = MemberGroupRepository()
    parent = repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Dział IT"))
    group = repository.create_obj(MemberGroup(id=None, organization_id=acme.pk, name="Backend"))
    assert group.id is not None and parent.id is not None
    MemberGroupModel.objects.filter(pk=group.id).update(parent_id=parent.id)

    renamed = repository.update_obj(replace(group, name="API"), frozenset({"name"}))

    assert renamed.name == "API"
    assert renamed.parent_id == parent.id
