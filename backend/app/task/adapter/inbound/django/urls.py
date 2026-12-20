from django.urls import path

from app.shared.adapter.inbound.django.container import get_container
from app.task.adapter.inbound.django.organization_task_view import OrganizationTasksView

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/tasks/",
        OrganizationTasksView.as_view(list_organization_tasks=container.list_organization_tasks),
        name="list-organization-tasks",
    ),
]
