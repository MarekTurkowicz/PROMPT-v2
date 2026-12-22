from django.db.models import Q

from app.annotation.adapter.outbound.relational_db.mappers.attachment_mapper import AttachmentMapper
from app.annotation.adapter.outbound.relational_db.models.attachment import (
    Attachment as AttachmentModel,
)
from app.annotation.core.domain.attachment_list import AttachmentListItem
from app.annotation.core.domain.entities.attachment import Attachment as AttachmentEntity
from app.annotation.core.ports.spi.db.repositories.attachment_port import AttachmentPort


class AttachmentRepository(AttachmentPort):
    def get_by_id(self, organization_id: int, attachment_id: int) -> AttachmentEntity | None:
        in_organization = (
            Q(task__project__organization_id=organization_id)
            | Q(comment__task__project__organization_id=organization_id)
            | Q(comment__project__organization_id=organization_id)
        )
        model = AttachmentModel.objects.filter(in_organization, pk=attachment_id).first()
        return None if model is None else AttachmentMapper.to_entity(model)

    def get_list_for_task(self, task_id: int) -> list[AttachmentListItem]:
        models = (
            AttachmentModel.objects.filter(task_id=task_id)
            .select_related("uploaded_by__user")
            .order_by("created_at", "id")
        )
        return [
            AttachmentListItem(
                attachment=AttachmentMapper.to_entity(model),
                uploader_first_name=model.uploaded_by.user.first_name,
                uploader_last_name=model.uploaded_by.user.last_name,
            )
            for model in models
        ]

    def get_file_keys_for_thread(self, comment_id: int) -> list[str]:
        in_thread = Q(comment_id=comment_id) | Q(comment__parent_id=comment_id)
        return list(AttachmentModel.objects.filter(in_thread).values_list("file", flat=True))

    def create_obj(self, attachment: AttachmentEntity) -> AttachmentEntity:
        model = AttachmentMapper.to_model(attachment)
        model.pk = None
        model.save(force_insert=True)
        return AttachmentMapper.to_entity(model)

    def delete_by_id(self, attachment_id: int) -> None:
        AttachmentModel.objects.filter(pk=attachment_id).delete()
