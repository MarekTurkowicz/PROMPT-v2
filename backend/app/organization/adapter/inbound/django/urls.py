from django.urls import path

from app.organization.adapter.inbound.django.invitation_views import (
    AcceptInvitationView,
    DeclineInvitationView,
)
from app.organization.adapter.inbound.django.organization_members_view import (
    OrganizationMembersView,
)
from app.organization.adapter.inbound.django.organization_settings_view import (
    OrganizationSettingsView,
)
from app.organization.adapter.inbound.django.organization_view import OrganizationView
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path(
        "",
        OrganizationView.as_view(create_organization=container.create_organization),
        name="create-organization",
    ),
    path(
        "<int:organization_id>/settings/",
        OrganizationSettingsView.as_view(
            update_organization_settings=container.update_organization_settings,
        ),
        name="update-organization-settings",
    ),
    path(
        "<int:organization_id>/members/",
        OrganizationMembersView.as_view(
            add_organization_member=container.add_organization_member,
            get_organization_member_list=container.get_organization_member_list,
        ),
        name="organization-members",
    ),
    path(
        "<int:organization_id>/invitation/accept/",
        AcceptInvitationView.as_view(accept_invitation=container.accept_invitation),
        name="accept-invitation",
    ),
    path(
        "<int:organization_id>/invitation/decline/",
        DeclineInvitationView.as_view(decline_invitation=container.decline_invitation),
        name="decline-invitation",
    ),
]
