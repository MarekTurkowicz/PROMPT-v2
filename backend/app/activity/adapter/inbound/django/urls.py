from django.urls import path

from app.activity.adapter.inbound.django.activity_view import ActivityView
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

urlpatterns = [
    path(
        "organizations/<int:organization_id>/logs/",
        ActivityView.as_view(get_activity_list=container.get_activity_list),
        name="get-activity-list",
    ),
]
