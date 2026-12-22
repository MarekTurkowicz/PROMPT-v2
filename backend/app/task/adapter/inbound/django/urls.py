from django.urls import path

from app.shared.adapter.inbound.django.container import get_container
from app.task.adapter.inbound.django.organization_task_view import OrganizationTasksView
from app.task.adapter.inbound.django.task_status_view import (
    TaskStatusesView,
    TaskStatusOrderView,
    TaskStatusView,
)
from app.task.adapter.inbound.django.task_view import ProjectTasksView, TaskView

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/tasks/",
        OrganizationTasksView.as_view(get_organization_task_list=container.get_organization_task_list),
        name="get-organization-task-list",
    ),
    path(
        "organizations/<int:organization_id>/projects/<int:project_id>/tasks/",
        ProjectTasksView.as_view(create_task=container.create_task),
        name="project-tasks",
    ),
    path(
        "organizations/<int:organization_id>/tasks/<int:task_id>/",
        TaskView.as_view(
            get_task_details=container.get_task_details,
            update_task=container.update_task,
        ),
        name="task-details",
    ),
    path(
        "organizations/<int:organization_id>/statuses/",
        TaskStatusesView.as_view(
            get_task_status_list=container.get_task_status_list,
            create_task_status=container.create_task_status,
            delete_task_statuses=container.delete_task_statuses,
        ),
        name="task-statuses",
    ),
    path(
        "organizations/<int:organization_id>/statuses/order/",
        TaskStatusOrderView.as_view(reorder_task_statuses=container.reorder_task_statuses),
        name="task-statuses-order",
    ),
    path(
        "organizations/<int:organization_id>/statuses/<int:status_id>/",
        TaskStatusView.as_view(update_task_status=container.update_task_status),
        name="task-status",
    ),
]
