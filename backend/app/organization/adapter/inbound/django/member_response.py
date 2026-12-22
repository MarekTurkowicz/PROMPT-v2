from app.organization.core.domain.member_list import MemberListItem


def member_payload(item: MemberListItem) -> dict[str, object]:
    member = item.member
    return {
        "id": member.id,
        "user_id": member.user_id,
        "first_name": item.first_name,
        "last_name": item.last_name,
        "email": member.email,
        "account_email": item.account_email,
        "phone": member.phone,
        "job_title": member.job_title,
        "avatar_url": member.avatar_url,
        "status": member.status.value,
        "joined_at": None if member.joined_at is None else member.joined_at.isoformat(),
    }
