from rest_framework import serializers

from app.annotation.core.ports.api.commands.create_comment_attachment_command import (
    CreateCommentAttachmentCommand,
)
from app.annotation.core.ports.api.commands.create_task_attachment_command import (
    CreateTaskAttachmentCommand,
)


class CreateAttachmentDeserializer(
    serializers.Serializer[CreateTaskAttachmentCommand | CreateCommentAttachmentCommand]
):
    file = serializers.FileField()

    def create_task_command(self, organization_id: int, task_id: int) -> CreateTaskAttachmentCommand:
        file = self.validated_data["file"]
        return CreateTaskAttachmentCommand(
            organization_id=organization_id,
            task_id=task_id,
            file_name=file.name,
            size_bytes=file.size,
            content=file,
        )

    def create_comment_command(self, organization_id: int, comment_id: int) -> CreateCommentAttachmentCommand:
        file = self.validated_data["file"]
        return CreateCommentAttachmentCommand(
            organization_id=organization_id,
            comment_id=comment_id,
            file_name=file.name,
            size_bytes=file.size,
            content=file,
        )
