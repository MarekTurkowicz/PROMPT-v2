from app.annotation.adapter.outbound.relational_db.models.comment import Comment as CommentModel
from app.annotation.core.domain.entities.comment import Comment as CommentEntity
from app.annotation.core.domain.exceptions import StoredCommentTooLongError
from app.annotation.core.domain.value_objects.comment_content import CommentContent
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class CommentMapper(BaseMapper[CommentModel, CommentEntity]):
    @staticmethod
    def to_entity(model: CommentModel) -> CommentEntity:
        if len(model.content) > CommentContent.MAX_LENGTH:
            raise StoredCommentTooLongError(model.pk, len(model.content), CommentContent.MAX_LENGTH)
        return CommentEntity(
            id=model.pk,
            author_id=model.author_id,
            content=CommentContent(model.content),
            task_id=model.task_id,
            project_id=model.project_id,
            parent_id=model.parent_id,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    @staticmethod
    def to_model(entity: CommentEntity) -> CommentModel:
        model = CommentModel(
            author_id=entity.author_id,
            content=entity.content.value,
            task_id=entity.task_id,
            project_id=entity.project_id,
            parent_id=entity.parent_id,
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        if entity.updated_at is not None:
            model.updated_at = entity.updated_at
        return model
