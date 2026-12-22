from django.urls import path

from app.organization.adapter.inbound.django.organization_details_view import (
    OrganizationDetailsView,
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
        ),
        name="add-organization-member",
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
