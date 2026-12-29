from collections import defaultdict

from django.db import transaction
from django.db.models import Q

from app.annotation.adapter.outbound.relational_db.mappers.comment_mapper import CommentMapper
from app.annotation.adapter.outbound.relational_db.models.comment import Comment as CommentModel
from app.annotation.core.domain.comment_thread import CommentThread, CommentWithAuthor
from app.annotation.core.domain.entities.comment import Comment as CommentEntity
from app.annotation.core.domain.exceptions import CommentNotFoundError
from app.annotation.core.ports.spi.db.repositories.comment_port import CommentPort
from app.shared.core.domain.entity_list_page import EntityListPage


class CommentRepository(CommentPort):
    def get_by_id(self, organization_id: int, comment_id: int) -> CommentEntity | None:
        in_organization = Q(task__project__organization_id=organization_id) | Q(
            project__organization_id=organization_id
        )
        model = CommentModel.objects.filter(in_organization, pk=comment_id).first()
        return None if model is None else CommentMapper.to_entity(model)

    def get_thread_page(
        self,
        task_id: int | None,
        project_id: int | None,
        limit: int,
        offset: int,
    ) -> EntityListPage[CommentThread]:
        comments = CommentModel.objects.select_related("author__user").order_by("created_at", "id")
        roots = comments.filter(Q(task_id=task_id, project_id=project_id), parent__isnull=True)
        total = roots.count()
        page = list(roots[offset : offset + limit])

        replies: defaultdict[int | None, list[CommentWithAuthor]] = defaultdict(list)
        for reply in comments.filter(parent_id__in=[root.pk for root in page]):
            replies[reply.parent_id].append(_with_author(reply))

        items = tuple(
            CommentThread(root=_with_author(root), replies=tuple(replies[root.pk])) for root in page
        )
        return EntityListPage(items=items, total=total)

    def count_replies(self, comment_id: int) -> int:
        return CommentModel.objects.filter(parent_id=comment_id).count()

    def create_obj(self, comment: CommentEntity) -> CommentEntity:
        model = CommentMapper.to_model(comment)
        model.pk = None
        model.save(force_insert=True)
        return CommentMapper.to_entity(model)

    def update_content(self, comment: CommentEntity) -> CommentEntity:
        model = CommentMapper.to_model(comment)
        try:
            with transaction.atomic():
                model.save(update_fields=["content", "updated_at"])
        except CommentModel.NotUpdated as error:
            raise CommentNotFoundError(model.pk) from error
        return CommentMapper.to_entity(model)

    def delete_with_replies(self, comment_id: int) -> None:
        # The replies go with their parent: Comment.parent is on_delete=CASCADE.
        CommentModel.objects.filter(pk=comment_id).delete()


def _with_author(model: CommentModel) -> CommentWithAuthor:
    user = model.author.user
    return CommentWithAuthor(
        comment=CommentMapper.to_entity(model),
        author_first_name=user.first_name,
        author_last_name=user.last_name,
    )
