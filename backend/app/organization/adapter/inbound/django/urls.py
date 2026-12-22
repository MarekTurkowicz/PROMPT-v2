from django.urls import path

from app.organization.adapter.inbound.django.organization_member_view import (
    OrganizationMemberView,
    OwnMemberProfileView,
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
        "<int:organization_id>/members/me/",
        OwnMemberProfileView.as_view(
            get_own_member_profile=container.get_own_member_profile,
            update_own_member_profile=container.update_own_member_profile,
        ),
        name="organization-own-member-profile",
    ),
    path(
        "<int:organization_id>/members/<int:member_id>/",
        OrganizationMemberView.as_view(
            get_organization_member=container.get_organization_member,
            update_member_profile=container.update_member_profile,
        ),
        name="organization-member",
    ),
]
