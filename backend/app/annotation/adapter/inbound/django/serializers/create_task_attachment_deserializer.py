from rest_framework import serializers

from app.annotation.core.ports.api.commands.create_task_attachment_command import (
    CreateTaskAttachmentCommand,
)


class CreateTaskAttachmentDeserializer(serializers.Serializer[CreateTaskAttachmentCommand]):
    file = serializers.FileField()

    def create_command(self, organization_id: int, task_id: int) -> CreateTaskAttachmentCommand:
        file = self.validated_data["file"]
        return CreateTaskAttachmentCommand(
            organization_id=organization_id,
            task_id=task_id,
            file_name=file.name,
            size_bytes=file.size,
            content=file,
        )
