from django.urls import path

from app.project.adapter.inbound.django.milestone_view import (
    ProjectMilestonesView,
    ProjectMilestoneView,
)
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
    path(
        "organizations/<int:organization_id>/projects/<int:project_id>/milestones/",
        ProjectMilestonesView.as_view(
            get_milestone_list=container.get_milestone_list,
            create_milestone=container.create_milestone,
        ),
        name="project-milestones",
    ),
    path(
        "organizations/<int:organization_id>/projects/<int:project_id>/milestones/<int:milestone_id>/",
        ProjectMilestoneView.as_view(
            update_milestone=container.update_milestone,
            delete_milestone=container.delete_milestone,
        ),
        name="project-milestone",
    ),
]
