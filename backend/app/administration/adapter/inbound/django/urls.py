from django.urls import path

from app.administration.adapter.inbound.django.admin_organization_view import (
    AdminOrganizationListView,
    AdminOrganizationView,
)
from app.administration.adapter.inbound.django.admin_user_view import (
    AdminUserListView,
    AdminUserView,
)
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path(
        "organizations/",
        AdminOrganizationListView.as_view(get_admin_organization_list=container.get_admin_organization_list),
        name="admin-organization-list",
    ),
    path(
        "organizations/<int:organization_id>/",
        AdminOrganizationView.as_view(set_organization_active=container.set_organization_active),
        name="admin-organization",
    ),
    path(
        "users/",
        AdminUserListView.as_view(get_admin_user_list=container.get_admin_user_list),
        name="admin-user-list",
    ),
    path(
        "users/<int:user_id>/",
        AdminUserView.as_view(set_user_active=container.set_user_active),
        name="admin-user",
    ),
]
