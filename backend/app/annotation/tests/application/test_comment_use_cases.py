from datetime import date

import pytest

from app.access.core.application.authorizer import Authorizer
from app.access.core.domain.entities.organization_access import OrganizationAccess
from app.access.core.domain.enums.permission_enum import PermissionEnum
from app.access.core.domain.exceptions import AccessDeniedError
from app.annotation.core.application.comment_target_checker import CommentTargetChecker
from app.annotation.core.application.create_comment_use_case import CreateCommentUseCase
from app.annotation.core.application.get_comment_list_use_case import GetCommentListUseCase
from app.annotation.core.domain.comment_thread import CommentThread
from app.annotation.core.domain.entities.comment import Comment
from app.annotation.core.domain.exceptions import (
    CommentAuthorNotMemberError,
    InvalidCommentContentError,
    InvalidCommentTargetError,
    InvalidParentCommentError,
)
from app.annotation.core.domain.value_objects.comment_content import CommentContent
from app.annotation.core.ports.api.commands.create_comment_command import CreateCommentCommand
from app.annotation.core.ports.api.queries.get_comment_list_query import GetCommentListQuery
from app.organization.core.domain.entities.organization_member import OrganizationMember
from app.organization.core.domain.enums.member_status import MemberStatus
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
        self.page_calls: list[tuple[int | None, int | None, int, int]] = []

    def get_by_id(self, comment_id: int) -> Comment | None:
        return self.comments.get(comment_id)

    def get_thread_page(
        self, task_id: int | None, project_id: int | None, limit: int, offset: int
    ) -> EntityListPage[CommentThread]:
        self.page_calls.append((task_id, project_id, limit, offset))
        return EntityListPage(items=(), total=0)

    def create_obj(self, comment: Comment) -> Comment:
        self.created.append(comment)
        return comment


class TaskRepositoryFake:
    def exists_in_organization(self, task_id: int, organization_id: int) -> bool:
        return (task_id, organization_id) == (TASK_ID, ORGANIZATION_ID)

    def get_task_page_for_organization(
        self,
        organization_id: int,
        today: date,
        project_id: int | None,
        only_overdue: bool,
        limit: int,
        offset: int,
    ) -> EntityListPage[Task]:
        raise AssertionError


class ProjectRepositoryFake:
    def exists_in_organization(self, project_id: int, organization_id: int) -> bool:
        return (project_id, organization_id) == (PROJECT_ID, ORGANIZATION_ID)

    def get_project_page_for_organization(
        self, organization_id: int, limit: int, offset: int
    ) -> EntityListPage[Project]:
        raise AssertionError

    def create_obj(self, project_entity: Project) -> Project:
        raise AssertionError


class MemberRepositoryFake:
    def __init__(self, status: MemberStatus) -> None:
        self.member = OrganizationMember(
            id=MEMBER_ID, user_id=ACTOR.user_id, organization_id=ORGANIZATION_ID, status=status
        )

    def exists(self, organization_id: int, user_id: int) -> bool:
        raise AssertionError

    def get_by_id(self, member_id: int) -> OrganizationMember | None:
        raise AssertionError

    def get_member_by_user_id(self, organization_id: int, user_id: int) -> OrganizationMember | None:
        is_member = (organization_id, user_id) == (self.member.organization_id, self.member.user_id)
        return self.member if is_member else None

    def create_obj(self, member_entity: OrganizationMember) -> OrganizationMember:
        raise AssertionError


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
        MemberRepositoryFake(member_status),
        _checker(),
        Authorizer(AccessRepositoryFake(*permissions)),
    )


def _root(task_id: int | None = TASK_ID, parent_id: int | None = None) -> Comment:
    return Comment(
        id=50,
        author_id=MEMBER_ID,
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
    with pytest.raises(CommentAuthorNotMemberError):
        _create_use_case(CommentRepositoryFake()).execute(
            SUPERUSER, CreateCommentCommand(ORGANIZATION_ID, "Hello", task_id=TASK_ID)
        )


def test_superuser_with_a_suspended_membership_cannot_be_an_author() -> None:
    use_case = _create_use_case(CommentRepositoryFake(), member_status=MemberStatus.SUSPENDED)

    with pytest.raises(CommentAuthorNotMemberError):
        use_case.execute(
            Actor(user_id=ACTOR.user_id, is_superuser=True),
            CreateCommentCommand(ORGANIZATION_ID, "Hello", task_id=TASK_ID),
        )


def test_creating_requires_its_permission() -> None:
    with pytest.raises(AccessDeniedError):
        _create_use_case(CommentRepositoryFake(), PermissionEnum.GET_COMMENT_LIST).execute(
            ACTOR, CreateCommentCommand(ORGANIZATION_ID, "Hello", task_id=TASK_ID)
        )
