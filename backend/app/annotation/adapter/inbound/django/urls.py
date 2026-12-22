from django.urls import path

from app.annotation.adapter.inbound.django.attachment_view import (
    AttachmentDownloadView,
    AttachmentView,
    CommentAttachmentsView,
    TaskAttachmentsView,
)
from app.annotation.adapter.inbound.django.comment_view import CommentsView, CommentView
from app.shared.adapter.inbound.django.container import get_container

container = get_container()

comments_view = CommentsView.as_view(
    get_comment_list=container.get_comment_list,
    create_comment=container.create_comment,
)

urlpatterns = [
    path(
        "organizations/<int:organization_id>/tasks/<int:task_id>/comments/",
        comments_view,
        name="get-task-comments-list",
    ),
    path(
        "organizations/<int:organization_id>/projects/<int:project_id>/comments/",
        comments_view,
        name="get-project-comments-list",
    ),
    path(
        "organizations/<int:organization_id>/comments/<int:comment_id>/",
        CommentView.as_view(
            update_comment=container.update_comment,
            delete_comment=container.delete_comment,
        ),
        name="update-comment",
    ),
    path(
        "organizations/<int:organization_id>/tasks/<int:task_id>/attachments/",
        TaskAttachmentsView.as_view(
            get_task_attachment_list=container.get_task_attachment_list,
            create_task_attachment=container.create_task_attachment,
        ),
        name="get-task-attachments-list",
    ),
    path(
        "organizations/<int:organization_id>/comments/<int:comment_id>/attachments/",
        CommentAttachmentsView.as_view(create_comment_attachment=container.create_comment_attachment),
        name="create-comment-attachment",
    ),
    path(
        "organizations/<int:organization_id>/attachments/<int:attachment_id>/",
        AttachmentView.as_view(delete_attachment=container.delete_attachment),
        name="delete-attachment",
    ),
    path(
        "organizations/<int:organization_id>/attachments/<int:attachment_id>/download/",
        AttachmentDownloadView.as_view(download_attachment=container.download_attachment),
        name="download-attachment",
    ),
]
