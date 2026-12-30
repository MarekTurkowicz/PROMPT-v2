from dataclasses import replace
from datetime import date
from typing import BinaryIO

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.annotation.core.application.comment_target_checker import CommentTargetChecker
from app.annotation.core.application.create_comment_use_case import CreateCommentUseCase
from app.annotation.core.application.delete_comment_use_case import DeleteCommentUseCase
from app.annotation.core.application.get_comment_list_use_case import GetCommentListUseCase
from app.annotation.core.application.update_comment_use_case import UpdateCommentUseCase
from app.annotation.core.domain.attachment_list import AttachmentListItem
from app.annotation.core.domain.comment_thread import CommentThread
from app.annotation.core.domain.constants import THREAD_REPLIES_MAX_COUNT
from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.domain.exceptions import (
    CommentNotFoundError,
    InvalidCommentContentError,
    InvalidCommentTargetError,
    InvalidParentCommentError,
    NotActiveMemberError,
    NotCommentAuthorError,
    ThreadRepliesLimitReachedError,
)
from app.annotation.core.domain.value_objects.comment_content import CommentContent
from app.annotation.core.ports.api.commands.create_comment_command import CreateCommentCommand
from app.annotation.core.ports.api.commands.delete_comment_command import DeleteCommentCommand
from app.annotation.core.ports.api.commands.update_comment_command import UpdateCommentCommand
from app.annotation.core.ports.api.queries.get_comment_list_query import GetCommentListQuery
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
from app.organization.tests.fakes import OrganizationMemberRepositoryFake
from app.project.core.domain.entities.project import Project
from app.project.core.domain.exceptions import ProjectNotFoundError
from app.shared.core.domain.entity_list_page import EntityListPage
from app.shared.core.ports.api.actor import Actor
from app.task.core.domain.entities.task import Task
from app.task.core.domain.exceptions import TaskNotFoundError

ORGANIZATION_ID = 4
TASK_ID = 10
PROJECT_ID = 20
MEMBER_ID = 7
ACTOR = Actor(user_id=1, is_superuser=False)
SUPERUSER = Actor(user_id=99, is_superuser=True)


class CommentRepositoryFake:
    def __init__(self, *comments: Comment) -> None:
        self.comments = {comment.id: comment for comment in comments}
        self.created: list[Comment] = []
        self.updated: list[Comment] = []
        self.deleted: list[int] = []
        self.page_calls: list[tuple[int | None, int | None, int, int]] = []

    def get_by_id(self, organization_id: int, comment_id: int) -> Comment | None:
        return self.comments.get(comment_id) if organization_id == ORGANIZATION_ID else None

    def get_thread_page(
        self, task_id: int | None, project_id: int | None, limit: int, offset: int
    ) -> EntityListPage[CommentThread]:
        self.page_calls.append((task_id, project_id, limit, offset))
        return EntityListPage(items=(), total=0)

    def count_replies(self, comment_id: int) -> int:
        return sum(comment.parent_id == comment_id for comment in self.comments.values())

    def create_obj(self, comment: Comment) -> Comment:
        self.created.append(comment)
        return comment

    def update_content(self, comment: Comment) -> Comment:
        self.updated.append(comment)
        return comment

    def delete_with_replies(self, comment_id: int) -> None:
        self.deleted.append(comment_id)


class AttachmentRepositoryFake:
    def get_by_id(self, organization_id: int, attachment_id: int) -> Attachment | None:
        raise AssertionError

    def get_list_for_task(self, task_id: int) -> list[AttachmentListItem]:
        raise AssertionError

    def get_file_keys_for_thread(self, comment_id: int) -> list[str]:
        return [f"attachments/{comment_id}.pdf"]

    def create_obj(self, attachment: Attachment) -> Attachment:
        raise AssertionError

    def delete_by_id(self, attachment_id: int) -> None:
        raise AssertionError


class FileStorageFake:
    def __init__(self) -> None:
        self.deleted: list[str] = []

    def save(self, content: BinaryIO, extension: str) -> str:
        raise AssertionError

    def open(self, key: str) -> BinaryIO:
        raise AssertionError

    def delete(self, key: str) -> None:
        self.deleted.append(key)


class TaskRepositoryFake:
    def exists_in_organization(self, task_id: int, organization_id: int) -> bool:
        return (task_id, organization_id) == (TASK_ID, ORGANIZATION_ID)

    def get_by_id(self, task_id: int) -> Task | None:
        raise AssertionError

    def get_descendants(self, task_id: int) -> tuple[Task, ...]:
        raise AssertionError

    def create_obj(self, task: Task) -> Task:
        raise AssertionError

    def update_obj(self, task: Task, fields: frozenset[str]) -> Task:
        raise AssertionError

    def get_task_page_for_organization(
        self,
        organization_id: int,
        today: date,
        project_id: int | None,
        only_overdue: bool,
        only_without_status: bool,
        limit: int,
        offset: int,
    ) -> EntityListPage[Task]:
        raise AssertionError


class ProjectRepositoryFake:
    def exists_in_organization(self, project_id: int, organization_id: int) -> bool:
        return (project_id, organization_id) == (PROJECT_ID, ORGANIZATION_ID)

    def get_by_id(self, project_id: int) -> Project | None:
        raise AssertionError

    def get_project_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Project]:
        raise AssertionError

    def create_obj(self, project_entity: Project) -> Project:
        raise AssertionError


def _member_repository(status: MemberStatus = MemberStatus.ACTIVE) -> OrganizationMemberRepositoryFake:
    member = OrganizationMember(
        id=MEMBER_ID, user_id=ACTOR.user_id, organization_id=ORGANIZATION_ID, status=status
    )
    return OrganizationMemberRepositoryFake([member])


class AccessRepositoryFake:
    def __init__(self, *permissions: PermissionEnum) -> None:
        self.permissions = frozenset(permissions)

    def get_organization_access(self, user_id: int, organization_id: int) -> OrganizationAccess | None:
        return OrganizationAccess(is_active_member=True, permissions=self.permissions)


def _checker() -> CommentTargetChecker:
    return CommentTargetChecker(TaskRepositoryFake(), ProjectRepositoryFake())


def _list_use_case(repository: CommentRepositoryFake, *permissions: PermissionEnum) -> GetCommentListUseCase:
    return GetCommentListUseCase(repository, _checker(), Authorizer(AccessRepositoryFake(*permissions)))


def _create_use_case(
    repository: CommentRepositoryFake,
    *permissions: PermissionEnum,
    member_status: MemberStatus = MemberStatus.ACTIVE,
) -> CreateCommentUseCase:
    return CreateCommentUseCase(
        repository,
        _member_repository(member_status),
        _checker(),
        Authorizer(AccessRepositoryFake(*permissions)),
    )


def _root(task_id: int | None = TASK_ID, parent_id: int | None = None, author_id: int = MEMBER_ID) -> Comment:
    return Comment(
        id=50,
        author_id=author_id,
        content=CommentContent("Root"),
        task_id=task_id,
        project_id=PROJECT_ID if task_id is None else None,
        parent_id=parent_id,
    )


def test_lists_threads_of_a_task() -> None:
    repository = CommentRepositoryFake()

    _list_use_case(repository, PermissionEnum.GET_COMMENT_LIST).execute(
        ACTOR, GetCommentListQuery(ORGANIZATION_ID, task_id=TASK_ID, limit=5, offset=2)
    )

    assert repository.page_calls == [(TASK_ID, None, 5, 2)]


@pytest.mark.parametrize(
    ("query", "error"),
    [
        (GetCommentListQuery(ORGANIZATION_ID, task_id=TASK_ID + 1), TaskNotFoundError),
        (GetCommentListQuery(ORGANIZATION_ID + 1, task_id=TASK_ID), TaskNotFoundError),
        (GetCommentListQuery(ORGANIZATION_ID, project_id=PROJECT_ID + 1), ProjectNotFoundError),
        (GetCommentListQuery(ORGANIZATION_ID), InvalidCommentTargetError),
        (GetCommentListQuery(ORGANIZATION_ID, TASK_ID, PROJECT_ID), InvalidCommentTargetError),
    ],
)
def test_does_not_list_comments_of_an_unknown_target(
    query: GetCommentListQuery, error: type[Exception]
) -> None:
    repository = CommentRepositoryFake()

    with pytest.raises(error):
        _list_use_case(repository, PermissionEnum.GET_COMMENT_LIST).execute(ACTOR, query)
    assert repository.page_calls == []


def test_listing_requires_its_permission() -> None:
    with pytest.raises(AccessDeniedError):
        _list_use_case(CommentRepositoryFake(), PermissionEnum.CREATE_COMMENT).execute(
            ACTOR, GetCommentListQuery(ORGANIZATION_ID, task_id=TASK_ID)
        )


@pytest.mark.parametrize(("task_id", "project_id"), [(TASK_ID, None), (None, PROJECT_ID)])
def test_creates_comment_written_by_the_logged_in_member(task_id: int | None, project_id: int | None) -> None:
    repository = CommentRepositoryFake()

    _create_use_case(repository, PermissionEnum.CREATE_COMMENT).execute(
        ACTOR,
        CreateCommentCommand(ORGANIZATION_ID, "Hello", task_id=task_id, project_id=project_id),
    )

    assert repository.created == [
        Comment(
            id=None,
            author_id=MEMBER_ID,
            content=CommentContent("Hello"),
            task_id=task_id,
            project_id=project_id,
        )
    ]


def test_creates_reply() -> None:
    repository = CommentRepositoryFake(_root())

    _create_use_case(repository, PermissionEnum.CREATE_COMMENT).execute(
        ACTOR, CreateCommentCommand(ORGANIZATION_ID, "Reply", task_id=TASK_ID, parent_id=50)
    )

    assert repository.created[0].parent_id == 50


@pytest.mark.parametrize(
    ("replies", "is_accepted"), [(THREAD_REPLIES_MAX_COUNT - 1, True), (THREAD_REPLIES_MAX_COUNT, False)]
)
def test_a_thread_has_a_limited_number_of_replies(replies: int, is_accepted: bool) -> None:
    existing = [replace(_root(parent_id=50), id=100 + number) for number in range(replies)]
    repository = CommentRepositoryFake(_root(), *existing)
    use_case = _create_use_case(repository, PermissionEnum.CREATE_COMMENT)
    command = CreateCommentCommand(ORGANIZATION_ID, "Reply", task_id=TASK_ID, parent_id=50)

    if is_accepted:
        use_case.execute(ACTOR, command)
    else:
        with pytest.raises(ThreadRepliesLimitReachedError):
            use_case.execute(ACTOR, command)
    assert len(repository.created) == int(is_accepted)


@pytest.mark.parametrize(
    "existing",
    [
        pytest.param((), id="missing"),
        pytest.param((_root(parent_id=49),), id="reply"),
        pytest.param((_root(task_id=TASK_ID + 1),), id="another task"),
        pytest.param((_root(task_id=None),), id="project"),
    ],
)
def test_rejects_invalid_parent(existing: tuple[Comment, ...]) -> None:
    repository = CommentRepositoryFake(*existing)

    with pytest.raises(InvalidParentCommentError):
        _create_use_case(repository, PermissionEnum.CREATE_COMMENT).execute(
            ACTOR, CreateCommentCommand(ORGANIZATION_ID, "Reply", task_id=TASK_ID, parent_id=50)
        )
    assert repository.created == []


def test_rejects_blank_content() -> None:
    with pytest.raises(InvalidCommentContentError):
        _create_use_case(CommentRepositoryFake(), PermissionEnum.CREATE_COMMENT).execute(
            ACTOR, CreateCommentCommand(ORGANIZATION_ID, "  ", task_id=TASK_ID)
        )


def test_does_not_comment_on_a_task_of_another_organization() -> None:
    with pytest.raises(TaskNotFoundError):
        _create_use_case(CommentRepositoryFake(), PermissionEnum.CREATE_COMMENT).execute(
            ACTOR, CreateCommentCommand(ORGANIZATION_ID + 1, "Hello", task_id=TASK_ID)
        )


def test_superuser_outside_the_organization_cannot_be_an_author() -> None:
    with pytest.raises(NotActiveMemberError):
        _create_use_case(CommentRepositoryFake()).execute(
            SUPERUSER, CreateCommentCommand(ORGANIZATION_ID, "Hello", task_id=TASK_ID)
        )


def test_superuser_with_a_suspended_membership_cannot_be_an_author() -> None:
    use_case = _create_use_case(CommentRepositoryFake(), member_status=MemberStatus.SUSPENDED)

    with pytest.raises(NotActiveMemberError):
        use_case.execute(
            Actor(user_id=ACTOR.user_id, is_superuser=True),
            CreateCommentCommand(ORGANIZATION_ID, "Hello", task_id=TASK_ID),
        )


def test_creating_requires_its_permission() -> None:
    with pytest.raises(AccessDeniedError):
        _create_use_case(CommentRepositoryFake(), PermissionEnum.GET_COMMENT_LIST).execute(
            ACTOR, CreateCommentCommand(ORGANIZATION_ID, "Hello", task_id=TASK_ID)
        )


def _update_use_case(repository: CommentRepositoryFake, *permissions: PermissionEnum) -> UpdateCommentUseCase:
    return UpdateCommentUseCase(
        repository,
        _member_repository(),
        Authorizer(AccessRepositoryFake(*permissions)),
    )


def _delete_use_case(
    repository: CommentRepositoryFake,
    *permissions: PermissionEnum,
    storage: FileStorageFake | None = None,
) -> DeleteCommentUseCase:
    return DeleteCommentUseCase(
        repository,
        AttachmentRepositoryFake(),
        _member_repository(),
        storage or FileStorageFake(),
        Authorizer(AccessRepositoryFake(*permissions)),
    )


def test_author_edits_only_the_content() -> None:
    repository = CommentRepositoryFake(_root())

    _update_use_case(repository, PermissionEnum.UPDATE_COMMENT).execute(
        ACTOR, UpdateCommentCommand(ORGANIZATION_ID, 50, "Changed")
    )

    assert repository.updated == [replace(_root(), content=CommentContent("Changed"))]


@pytest.mark.parametrize("actor", [ACTOR, SUPERUSER])
def test_nobody_edits_a_comment_of_another_member(actor: Actor) -> None:
    repository = CommentRepositoryFake(_root(author_id=MEMBER_ID + 1))
    use_case = _update_use_case(repository, PermissionEnum.UPDATE_COMMENT, PermissionEnum.MODERATE_COMMENTS)

    with pytest.raises(NotCommentAuthorError):
        use_case.execute(actor, UpdateCommentCommand(ORGANIZATION_ID, 50, "Changed"))
    assert repository.updated == []


@pytest.mark.parametrize(
    ("organization_id", "comment_id"), [(ORGANIZATION_ID, 51), (ORGANIZATION_ID + 1, 50)]
)
def test_does_not_change_a_comment_outside_the_organization(organization_id: int, comment_id: int) -> None:
    repository = CommentRepositoryFake(_root())

    with pytest.raises(CommentNotFoundError):
        _update_use_case(repository, PermissionEnum.UPDATE_COMMENT).execute(
            ACTOR, UpdateCommentCommand(organization_id, comment_id, "Changed")
        )
    with pytest.raises(CommentNotFoundError):
        _delete_use_case(repository, PermissionEnum.DELETE_COMMENT).execute(
            ACTOR, DeleteCommentCommand(organization_id, comment_id)
        )
    assert repository.updated == []
    assert repository.deleted == []


def test_author_deletes_own_comment() -> None:
    repository = CommentRepositoryFake(_root())

    storage = FileStorageFake()

    _delete_use_case(repository, PermissionEnum.DELETE_COMMENT, storage=storage).execute(
        ACTOR, DeleteCommentCommand(ORGANIZATION_ID, 50)
    )

    assert repository.deleted == [50]
    assert storage.deleted == ["attachments/50.pdf"]


def test_deleting_a_comment_of_another_member_requires_moderation() -> None:
    repository = CommentRepositoryFake(_root(author_id=MEMBER_ID + 1))
    command = DeleteCommentCommand(ORGANIZATION_ID, 50)
    storage = FileStorageFake()

    with pytest.raises(AccessDeniedError):
        _delete_use_case(repository, PermissionEnum.DELETE_COMMENT, storage=storage).execute(ACTOR, command)
    assert repository.deleted == []
    assert storage.deleted == []

    _delete_use_case(repository, PermissionEnum.DELETE_COMMENT, PermissionEnum.MODERATE_COMMENTS).execute(
        ACTOR, command
    )
    assert repository.deleted == [50]


def test_editing_and_deleting_require_their_permissions() -> None:
    repository = CommentRepositoryFake(_root())

    with pytest.raises(AccessDeniedError):
        _update_use_case(repository, PermissionEnum.DELETE_COMMENT).execute(
            ACTOR, UpdateCommentCommand(ORGANIZATION_ID, 50, "Changed")
        )
    with pytest.raises(AccessDeniedError):
        _delete_use_case(repository, PermissionEnum.UPDATE_COMMENT).execute(
            ACTOR, DeleteCommentCommand(ORGANIZATION_ID, 50)
        )
