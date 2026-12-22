from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.annotation.adapter.inbound.django.serializers.create_comment_deserializer import (
    CreateCommentDeserializer,
)
from app.annotation.adapter.inbound.django.serializers.get_comment_list_deserializer import (
    GetCommentListDeserializer,
)
from app.annotation.core.domain.comment_thread import CommentThread, CommentWithAuthor
from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.ports.api.create_comment_port import CreateCommentPort
from app.annotation.core.ports.api.get_comment_list_port import GetCommentListPort
from app.shared.adapter.inbound.django.actor import get_actor


class CommentsView(APIView):
    """Comments of a task or of a project, depending on which id is in the URL."""

    get_comment_list: GetCommentListPort = None  # type: ignore[assignment]
    create_comment: CreateCommentPort = None  # type: ignore[assignment]

    def get(
        self,
        request: Request,
        organization_id: int,
        task_id: int | None = None,
        project_id: int | None = None,
    ) -> Response:
        serializer = GetCommentListDeserializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        query = serializer.create_query(organization_id, task_id, project_id)
        page = self.get_comment_list.execute(get_actor(request), query)
        return Response(
            {
                "items": [_thread_payload(thread) for thread in page.items],
                "total": page.total,
                "offset": query.offset,
                "limit": query.limit,
            },
            status=status.HTTP_200_OK,
        )

    def post(
        self,
        request: Request,
        organization_id: int,
        task_id: int | None = None,
        project_id: int | None = None,
    ) -> Response:
        serializer = CreateCommentDeserializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        command = serializer.create_command(organization_id, task_id, project_id)
        comment = self.create_comment.execute(get_actor(request), command)
        return Response(_comment_payload(comment), status=status.HTTP_201_CREATED)


def _thread_payload(thread: CommentThread) -> dict[str, object]:
    return {
        **_with_author_payload(thread.root),
        "replies": [_with_author_payload(reply) for reply in thread.replies],
    }


def _with_author_payload(item: CommentWithAuthor) -> dict[str, object]:
    return {
        **_comment_payload(item.comment),
        "author_first_name": item.author_first_name,
        "author_last_name": item.author_last_name,
    }


def _comment_payload(comment: Comment) -> dict[str, object]:
    return {
        "id": comment.id,
        "task_id": comment.task_id,
        "project_id": comment.project_id,
        "parent_id": comment.parent_id,
        "author_id": comment.author_id,
        "content": comment.content.value,
        "created_at": None if comment.created_at is None else comment.created_at.isoformat(),
        "updated_at": None if comment.updated_at is None else comment.updated_at.isoformat(),
    }
