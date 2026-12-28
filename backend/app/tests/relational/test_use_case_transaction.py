import pytest

from app.access.adapter.outbound.relational_db.models.user import User
from app.activity.adapter.outbound.relational_db.models.activity_log import (
    ActivityLog as ActivityLogModel,
)
from app.dependencies_container import DependenciesContainer
from app.notification.adapter.outbound.relational_db.repositories.notification_repository import (
    NotificationRepository,
)
from app.notification.core.domain.entities.notification import Notification
from app.organization.adapter.outbound.relational_db.models.organization import Organization
from app.organization.adapter.outbound.relational_db.models.organization_member import (
    OrganizationMember as OrganizationMemberModel,
)
from app.organization.core.ports.api.commands.add_organization_member_command import (
    AddOrganizationMemberCommand,
)
from app.shared.core.ports.api.actor import Actor


class NotificationFailedError(Exception):
    pass


@pytest.fixture
def failing_notification(monkeypatch: pytest.MonkeyPatch) -> None:
    def create_notification(self: NotificationRepository, notification: Notification) -> Notification:
        assert OrganizationMemberModel.objects.exists()
        assert ActivityLogModel.objects.exists()
        raise NotificationFailedError

    monkeypatch.setattr(NotificationRepository, "create_notification", create_notification)


@pytest.mark.django_db(transaction=True)
def test_failing_notification_rolls_back_the_member_and_the_log_entry(failing_notification: None) -> None:
    organization = Organization.objects.create(name="Acme")
    user = User.objects.create_user(email="new@example.com")
    command = AddOrganizationMemberCommand(organization_id=organization.pk, account_email=user.email)

    with pytest.raises(NotificationFailedError):
        DependenciesContainer().add_organization_member.execute(Actor(user_id=1, is_superuser=True), command)

    assert not OrganizationMemberModel.objects.exists()
    assert not ActivityLogModel.objects.exists()
