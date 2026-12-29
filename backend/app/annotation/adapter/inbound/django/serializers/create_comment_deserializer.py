from rest_framework import serializers

from app.annotation.core.domain.constants import COMMENT_CONTENT_MAX_LENGTH
from app.annotation.core.ports.api.commands.create_comment_command import CreateCommentCommand


class CreateCommentDeserializer(serializers.Serializer[CreateCommentCommand]):
    content = serializers.CharField(max_length=COMMENT_CONTENT_MAX_LENGTH)
    parent_id = serializers.IntegerField(required=False, allow_null=True, min_value=1)

    def create_command(
        self, organization_id: int, task_id: int | None, project_id: int | None
    ) -> CreateCommentCommand:
        data = self.validated_data
        return CreateCommentCommand(
            organization_id=organization_id,
            content=data["content"],
            task_id=task_id,
            project_id=project_id,
            parent_id=data.get("parent_id"),
        )
