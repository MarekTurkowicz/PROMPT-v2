from django.urls import path

from app.project.adapter.inbound.django.project_view import (
    OrganizationProjectsView,
)
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/projects/",
        OrganizationProjectsView.as_view(
            get_organization_project_list=container.get_organization_project_list,
            create_project=container.create_project,
        ),
        name="get-organization-projects-list",
    ),
]
