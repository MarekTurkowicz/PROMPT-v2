from app.annotation.core.domain.entities.attachment import Attachment


def attachment_payload(attachment: Attachment) -> dict[str, object]:
    return {
        "id": attachment.id,
        "task_id": attachment.task_id,
        "comment_id": attachment.comment_id,
        "uploaded_by_id": attachment.uploaded_by_id,
        "name": attachment.original_name,
        "mime_type": attachment.mime_type,
        "size_bytes": attachment.size.value,
        "created_at": None if attachment.created_at is None else attachment.created_at.isoformat(),
    }
