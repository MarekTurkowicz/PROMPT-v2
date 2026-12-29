from app.organization.core.domain.enums.member_status import MemberStatus

# An invited member must be able to see the invitation notification.
INBOX_MEMBER_STATUSES = frozenset({MemberStatus.ACTIVE, MemberStatus.INVITED})
