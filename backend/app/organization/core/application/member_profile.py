from dataclasses import fields, replace

from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.ports.api.commands.member_profile_changes import MemberProfileChanges
from app.shared.core.utils import is_not_unset


def apply_profile_changes(member: OrganizationMember, changes: MemberProfileChanges) -> OrganizationMember:
    return replace(
        member,
        email=changes.email if is_not_unset(changes.email) else member.email,
        phone=changes.phone if is_not_unset(changes.phone) else member.phone,
        job_title=changes.job_title if is_not_unset(changes.job_title) else member.job_title,
        avatar_url=changes.avatar_url if is_not_unset(changes.avatar_url) else member.avatar_url,
    )


def get_changed_fields(changes: MemberProfileChanges) -> frozenset[str]:
    return frozenset(field.name for field in fields(changes) if is_not_unset(getattr(changes, field.name)))
