from django.urls import path

from app.organization.adapter.inbound.django.organization_details_view import (
    OrganizationDetailsView,
)
from app.organization.adapter.inbound.django.organization_group_members_view import (
    OrganizationGroupMembersView,
)
from app.organization.adapter.inbound.django.organization_groups_view import (
    OrganizationGroupsView,
    OrganizationGroupView,
)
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
    path(
        "<int:organization_id>/groups/",
        OrganizationGroupsView.as_view(
            get_group_list=container.get_group_list,
            create_group=container.create_group,
        ),
        name="organization-groups",
    ),
    path(
        "<int:organization_id>/groups/<int:group_id>/",
        OrganizationGroupView.as_view(
            update_group=container.update_group,
            delete_group=container.delete_group,
        ),
        name="organization-group",
    ),
    path(
        "<int:organization_id>/groups/<int:group_id>/members/",
        OrganizationGroupMembersView.as_view(
            add_members_to_group=container.add_members_to_group,
            remove_members_from_group=container.remove_members_from_group,
        ),
        name="organization-group-members",
    ),
    path(
        "<int:organization_id>/",
        OrganizationDetailsView.as_view(
            get_organization=container.get_organization,
            update_organization=container.update_organization,
        ),
        name="get-organization-details",
    ),
]
