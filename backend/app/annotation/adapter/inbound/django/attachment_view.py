from django.http import FileResponse
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.annotation.adapter.inbound.django.attachment_payload import attachment_payload
from app.annotation.adapter.inbound.django.serializers.create_attachment_deserializer import (
    CreateAttachmentDeserializer,
)
from app.annotation.adapter.inbound.django.upload_view import UploadView
from app.annotation.core.ports.api.commands.delete_attachment_command import DeleteAttachmentCommand
from app.annotation.core.ports.api.create_comment_attachment_port import CreateCommentAttachmentPort
from app.annotation.core.ports.api.create_task_attachment_port import CreateTaskAttachmentPort
from app.annotation.core.ports.api.delete_attachment_port import DeleteAttachmentPort
from app.annotation.core.ports.api.download_attachment_port import DownloadAttachmentPort
from app.annotation.core.ports.api.get_task_attachment_list_port import GetTaskAttachmentListPort
from app.annotation.core.ports.api.queries.download_attachment_query import DownloadAttachmentQuery
from app.annotation.core.ports.api.queries.get_task_attachment_list_query import (
    GetTaskAttachmentListQuery,
)
from app.shared.adapter.inbound.django.actor import get_actor


class TaskAttachmentsView(UploadView):
    get_task_attachment_list: GetTaskAttachmentListPort = None  # type: ignore[assignment]
    create_task_attachment: CreateTaskAttachmentPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, task_id: int) -> Response:
        query = GetTaskAttachmentListQuery(organization_id=organization_id, task_id=task_id)
        items = self.get_task_attachment_list.execute(get_actor(request), query)
        return Response(
            {
                "items": [
                    {
                        **attachment_payload(item.attachment),
                        "uploader_first_name": item.uploader_first_name,
                        "uploader_last_name": item.uploader_last_name,
                    }
                    for item in items
                ]
            },
            status=status.HTTP_200_OK,
        )

    def post(self, request: Request, organization_id: int, task_id: int) -> Response:
        serializer = CreateAttachmentDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_task_command(organization_id, task_id)
        attachment = self.create_task_attachment.execute(get_actor(request), command)
        return Response(attachment_payload(attachment), status=status.HTTP_201_CREATED)


class CommentAttachmentsView(UploadView):
    create_comment_attachment: CreateCommentAttachmentPort = None  # type: ignore[assignment]

    def post(self, request: Request, organization_id: int, comment_id: int) -> Response:
        serializer = CreateAttachmentDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_comment_command(organization_id, comment_id)
        attachment = self.create_comment_attachment.execute(get_actor(request), command)
        return Response(attachment_payload(attachment), status=status.HTTP_201_CREATED)


class AttachmentView(APIView):
    delete_attachment: DeleteAttachmentPort = None  # type: ignore[assignment]

    def delete(self, request: Request, organization_id: int, attachment_id: int) -> Response:
        command = DeleteAttachmentCommand(organization_id=organization_id, attachment_id=attachment_id)
        self.delete_attachment.execute(get_actor(request), command)
        return Response(status=status.HTTP_204_NO_CONTENT)


class AttachmentDownloadView(APIView):
    download_attachment: DownloadAttachmentPort = None  # type: ignore[assignment]

    def get(self, request: Request, organization_id: int, attachment_id: int) -> FileResponse:
        query = DownloadAttachmentQuery(organization_id=organization_id, attachment_id=attachment_id)
        download = self.download_attachment.execute(get_actor(request), query)
        # Always a download, never shown inline, so an uploaded file cannot run in our origin.
        return FileResponse(
            download.content,
            as_attachment=True,
            filename=download.attachment.original_name,
            content_type=download.attachment.mime_type,
        )
