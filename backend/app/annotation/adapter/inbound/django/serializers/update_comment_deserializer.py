from rest_framework import serializers

from app.annotation.core.domain.constants import COMMENT_CONTENT_MAX_LENGTH
from app.annotation.core.ports.api.commands.update_comment_command import UpdateCommentCommand


class UpdateCommentDeserializer(serializers.Serializer[UpdateCommentCommand]):
    content = serializers.CharField(max_length=COMMENT_CONTENT_MAX_LENGTH)

    def create_command(self, organization_id: int, comment_id: int) -> UpdateCommentCommand:
        return UpdateCommentCommand(
            organization_id=organization_id,
            comment_id=comment_id,
            content=self.validated_data["content"],
        )
