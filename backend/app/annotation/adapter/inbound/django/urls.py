from django.urls import path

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
]
