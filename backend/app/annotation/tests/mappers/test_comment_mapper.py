from datetime import UTC, datetime

from app.annotation.adapter.outbound.relational_db.mappers.comment_mapper import CommentMapper
from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.domain.value_objects.comment_content import CommentContent


def test_round_trip_keeps_every_field() -> None:
    comment = Comment(
        id=5,
        author_id=2,
        content=CommentContent("Hello"),
        task_id=3,
        parent_id=4,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        updated_at=datetime(2026, 1, 2, tzinfo=UTC),
    )

    assert CommentMapper.to_entity(CommentMapper.to_model(comment)) == comment
