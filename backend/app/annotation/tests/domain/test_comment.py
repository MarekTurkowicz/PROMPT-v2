import pytest

from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.domain.exceptions import InvalidCommentTargetError
from app.annotation.core.domain.value_objects.comment_content import CommentContent


def _comment(
    task_id: int | None = None, project_id: int | None = None, parent_id: int | None = None
) -> Comment:
    return Comment(
        id=1,
        author_id=2,
        content=CommentContent("Hi"),
        task_id=task_id,
        project_id=project_id,
        parent_id=parent_id,
    )


@pytest.mark.parametrize(("task_id", "project_id"), [(None, None), (3, 4)])
def test_belongs_to_exactly_one_of_task_and_project(task_id: int | None, project_id: int | None) -> None:
    with pytest.raises(InvalidCommentTargetError):
        _comment(task_id=task_id, project_id=project_id)


def test_can_be_replied_only_in_its_own_task_or_project() -> None:
    comment = _comment(task_id=3)

    assert comment.can_be_replied_in(task_id=3, project_id=None)
    assert not comment.can_be_replied_in(task_id=4, project_id=None)
    assert not comment.can_be_replied_in(task_id=None, project_id=3)


def test_reply_cannot_be_replied() -> None:
    assert not _comment(task_id=3, parent_id=9).can_be_replied_in(task_id=3, project_id=None)


@pytest.mark.parametrize(
    ("content", "member_ids"),
    [
        ("Hi @[member:42], meet @[member:7]!", {42, 7}),
        ("@[member:42] and again @[member:42]", {42}),
        ("@ann @[member:] @[member:x] @[member:-1] member:42 [member:42]", set()),
        (f"@[member:{'9' * 19}]", set()),
    ],
)
def test_finds_the_mentioned_members(content: str, member_ids: set[int]) -> None:
    assert CommentContent(content).mentioned_member_ids == member_ids
