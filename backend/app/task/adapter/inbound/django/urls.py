from django.urls import path

from app.shared.adapter.inbound.django.container import get_container
from app.task.adapter.inbound.django.organization_task_view import OrganizationTasksView

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/tasks/",
        OrganizationTasksView.as_view(get_organization_task_list=container.get_organization_task_list),
        name="get-organization-task-list",
    ),
]
