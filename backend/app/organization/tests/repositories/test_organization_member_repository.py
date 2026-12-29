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


def _member(
    organization: Organization, account_email: str, first: str, last: str, **fields: object
) -> OrganizationMember:
    user = User.objects.create_user(
        email=account_email, password="secret-pass", first_name=first, last_name=last
    )
    return OrganizationMember.objects.create(organization=organization, user=user, **fields)


@pytest.mark.django_db
def test_returns_members_sorted_by_name_with_account_data() -> None:
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    zielinska = _member(acme, "ola@example.com", "Ola", "Zielińska", status=MemberStatus.ACTIVE)
    nowak = _member(acme, "jan@example.com", "Jan", "Nowak", email="jan@acme.pl", status=MemberStatus.INVITED)
    _member(other, "obcy@example.com", "Adam", "Abacki")

    page = OrganizationMemberRepository().get_member_page_for_organization(acme.pk, None, None, 10, 0)

    assert page.total == 2
    assert [item.member.id for item in page.items] == [nowak.pk, zielinska.pk]
    first = page.items[0]
    assert (first.first_name, first.last_name, first.account_email) == ("Jan", "Nowak", "jan@example.com")
    assert first.member.email == "jan@acme.pl"


@pytest.mark.django_db
@pytest.mark.parametrize("search", ["nowak", "JAN@EXAMPLE", "acme.pl", "analit", "Jan Nowak", "nowak  jan"])
def test_search_covers_names_both_emails_and_job_title(search: str) -> None:
    acme = Organization.objects.create(name="Acme")
    nowak = _member(acme, "jan@example.com", "Jan", "Nowak", email="jan@acme.pl", job_title="Analityk")
    _member(acme, "ola@example.com", "Ola", "Zielińska")

    page = OrganizationMemberRepository().get_member_page_for_organization(acme.pk, search, None, 10, 0)

    assert [item.member.id for item in page.items] == [nowak.pk]


@pytest.mark.django_db
def test_search_needs_every_word_to_match_the_same_member() -> None:
    acme = Organization.objects.create(name="Acme")
    _member(acme, "jan@example.com", "Jan", "Nowak")
    _member(acme, "ola@example.com", "Ola", "Zielińska")

    page = OrganizationMemberRepository().get_member_page_for_organization(
        acme.pk, "Jan Zielińska", None, 10, 0
    )

    assert (page.items, page.total) == ((), 0)


@pytest.mark.django_db
def test_filters_by_status_and_pages() -> None:
    acme = Organization.objects.create(name="Acme")
    _member(acme, "a@example.com", "A", "A", status=MemberStatus.ACTIVE)
    second = _member(acme, "b@example.com", "B", "B", status=MemberStatus.ACTIVE)
    _member(acme, "c@example.com", "C", "C", status=MemberStatus.SUSPENDED)

    page = OrganizationMemberRepository().get_member_page_for_organization(
        acme.pk, None, MemberStatus.ACTIVE, 1, 1
    )

    assert page.total == 2
    assert [item.member.id for item in page.items] == [second.pk]


@pytest.mark.django_db
def test_returns_only_active_members_of_the_organization_among_the_given_ids() -> None:
    acme = Organization.objects.create(name="Acme")
    other = Organization.objects.create(name="Other")
    active = _member(acme, "a@example.com", "A", "A", status=MemberStatus.ACTIVE)
    ids = frozenset(
        member.pk
        for member in (
            active,
            _member(acme, "b@example.com", "B", "B", status=MemberStatus.SUSPENDED),
            _member(acme, "c@example.com", "C", "C", status=MemberStatus.INVITED),
            _member(other, "d@example.com", "D", "D", status=MemberStatus.ACTIVE),
        )
    )

    assert OrganizationMemberRepository().get_active_member_ids(acme.pk, ids) == {active.pk}
