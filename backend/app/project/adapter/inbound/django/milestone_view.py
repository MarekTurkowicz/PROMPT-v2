from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.project.adapter.inbound.django.serializers.create_milestone_deserializer import (
    CreateMilestoneDeserializer,
)
from app.project.adapter.inbound.django.serializers.get_milestone_list_deserializer import (
    GetMilestoneListDeserializer,
)
from app.project.adapter.inbound.django.serializers.update_milestone_deserializer import (
    UpdateMilestoneDeserializer,
)
from app.project.core.domain.entities.milestone import Milestone
from app.project.core.ports.api.commands.delete_milestone_command import DeleteMilestoneCommand
from app.project.core.ports.api.create_milestone_port import CreateMilestonePort
from app.project.core.ports.api.delete_milestone_port import DeleteMilestonePort
from app.project.core.ports.api.get_milestone_list_port import GetMilestoneListPort
from app.project.core.ports.api.update_milestone_port import UpdateMilestonePort
from app.shared.adapter.inbound.django.actor import get_actor


class ProjectMilestonesView(APIView):
    get_milestone_list: GetMilestoneListPort = None  # type: ignore[assignment]  # set via as_view()
    create_milestone: CreateMilestonePort = None  # type: ignore[assignment]  # set via as_view()

    def get(
        self, request: Request, organization_id: int, project_id: int, *args: object, **kwargs: object
    ) -> Response:
        serializer = GetMilestoneListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id, project_id)
        page = self.get_milestone_list.execute(get_actor(request), query)
        return Response(
            {
                "items": [
                    {
                        **_milestone_payload(item.milestone),
                        "done_tasks": item.done_tasks,
                        "total_tasks": item.total_tasks,
                        "progress": item.percent,
                    }
                    for item in page.items
                ],
                "total": page.total,
                "offset": query.offset,
                "limit": query.limit,
            },
            status=status.HTTP_200_OK,
        )

    def post(
        self, request: Request, organization_id: int, project_id: int, *args: object, **kwargs: object
    ) -> Response:
        serializer = CreateMilestoneDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, project_id)
        milestone = self.create_milestone.execute(get_actor(request), command)
        return Response(_milestone_payload(milestone), status=status.HTTP_201_CREATED)


class ProjectMilestoneView(APIView):
    update_milestone: UpdateMilestonePort = None  # type: ignore[assignment]  # set via as_view()
    delete_milestone: DeleteMilestonePort = None  # type: ignore[assignment]  # set via as_view()

    def patch(
        self,
        request: Request,
        organization_id: int,
        project_id: int,
        milestone_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        serializer = UpdateMilestoneDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, project_id, milestone_id)
        milestone = self.update_milestone.execute(get_actor(request), command)
        return Response(_milestone_payload(milestone), status=status.HTTP_200_OK)

    def delete(
        self,
        request: Request,
        organization_id: int,
        project_id: int,
        milestone_id: int,
        *args: object,
        **kwargs: object,
    ) -> Response:
        command = DeleteMilestoneCommand(
            organization_id=organization_id,
            project_id=project_id,
            milestone_id=milestone_id,
        )
        self.delete_milestone.execute(get_actor(request), command)
        return Response(status=status.HTTP_204_NO_CONTENT)


def _milestone_payload(milestone: Milestone) -> dict[str, object]:
    return {
        "id": milestone.id,
        "project_id": milestone.project_id,
        "name": milestone.name,
        "status": milestone.status.value,
        "due_date": None if milestone.due_date is None else milestone.due_date.isoformat(),
        "position": milestone.position,
    }
