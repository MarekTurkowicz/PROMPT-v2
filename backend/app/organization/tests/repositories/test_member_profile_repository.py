from dataclasses import replace

import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember,
)
from app.organization.adapter.outbound.relational_db.repositories.organization_member_repository import (
    OrganizationMemberRepository,
)
from app.organization.core.domain.enums.member_status import MemberStatus


@pytest.mark.django_db
def test_reads_one_member_of_the_organization_by_id_and_by_user() -> None:
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    user = User.objects.create_user(email="jan@example.com", password="secret-pass", first_name="Jan")
    member = OrganizationMember.objects.create(organization=acme, user=user, phone="555")
    repository = OrganizationMemberRepository()

    item = repository.get_member_item(acme.pk, member.pk)
    assert item is not None
    assert (item.member.phone, item.first_name, item.account_email) == ("555", "Jan", "jan@example.com")
    assert repository.get_member_item(other.pk, member.pk) is None
    by_user = repository.get_member_by_user_id(acme.pk, user.pk)
    assert by_user is not None and by_user.id == member.pk
    assert repository.get_member_by_user_id(other.pk, user.pk) is None


@pytest.mark.django_db
def test_update_profile_keeps_a_status_changed_in_the_meantime() -> None:
    acme = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="jan@example.com", password="secret-pass")
    member = OrganizationMember.objects.create(organization=acme, user=user, status=MemberStatus.ACTIVE)
    repository = OrganizationMemberRepository()
    item = repository.get_member_item(acme.pk, member.pk)
    assert item is not None
    OrganizationMember.objects.filter(pk=member.pk).update(status=MemberStatus.SUSPENDED)

    repository.update_profile(
        replace(item.member, job_title="Lider", email=None), frozenset({"job_title", "email"})
    )

    stored = OrganizationMember.objects.get(pk=member.pk)
    assert (stored.job_title, stored.status) == ("Lider", MemberStatus.SUSPENDED)


@pytest.mark.django_db
def test_parallel_updates_of_different_profile_fields_are_both_kept() -> None:
    acme = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="jan@example.com", password="secret-pass")
    member = OrganizationMember.objects.create(organization=acme, user=user)
    repository = OrganizationMemberRepository()
    read_before = repository.get_by_id(member.pk)
    assert read_before is not None

    repository.update_profile(replace(read_before, job_title="Lider"), frozenset({"job_title"}))
    repository.update_profile(replace(read_before, phone="555"), frozenset({"phone"}))

    member.refresh_from_db()
    assert (member.job_title, member.phone) == ("Lider", "555")


@pytest.mark.django_db
def test_update_profile_does_not_touch_a_member_of_another_organization() -> None:
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    user = User.objects.create_user(email="jan@example.com", password="secret-pass")
    member = OrganizationMember.objects.create(organization=acme, user=user, phone="123")
    repository = OrganizationMemberRepository()
    entity = repository.get_by_id(member.pk)
    assert entity is not None

    repository.update_profile(replace(entity, organization_id=other.pk, phone="555"), frozenset({"phone"}))

    member.refresh_from_db()
    assert member.phone == "123"
