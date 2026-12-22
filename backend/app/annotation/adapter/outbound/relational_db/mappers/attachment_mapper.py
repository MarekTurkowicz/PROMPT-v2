from app.annotation.adapter.outbound.relational_db.models.attachment import (
    Attachment as AttachmentModel,
)
from app.annotation.core.domain.entities.attachment import Attachment as AttachmentEntity
from app.annotation.core.domain.value_objects.file_size import FileSize
from app.shared.core.ports.spi.db.base_mapper import BaseMapper


class AttachmentMapper(BaseMapper[AttachmentModel, AttachmentEntity]):
    @staticmethod
    def to_entity(model: AttachmentModel) -> AttachmentEntity:
        return AttachmentEntity(
            id=model.pk,
            uploaded_by_id=model.uploaded_by_id,
            file_key=model.file.name or "",
            original_name=model.original_name,
            mime_type=model.mime_type,
            size=FileSize(model.size_bytes),
            task_id=model.task_id,
            comment_id=model.comment_id,
            expense_id=model.expense_id,
            created_at=model.created_at,
        )

    @staticmethod
    def to_model(entity: AttachmentEntity) -> AttachmentModel:
        model = AttachmentModel(
            uploaded_by_id=entity.uploaded_by_id,
            file=entity.file_key,
            original_name=entity.original_name,
            mime_type=entity.mime_type,
            size_bytes=entity.size.value,
            task_id=entity.task_id,
            comment_id=entity.comment_id,
            expense_id=entity.expense_id,
        )
        if entity.id is not None:
            model.pk = entity.id
        if entity.created_at is not None:
            model.created_at = entity.created_at
        return model
