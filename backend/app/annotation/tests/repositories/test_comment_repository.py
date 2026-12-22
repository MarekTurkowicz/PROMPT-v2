from dataclasses import replace

import pytest
from pytest_django import DjangoAssertNumQueries

from app.annotation.adapter.outbound.relational_db.mappers.comment_mapper import CommentMapper
from app.annotation.adapter.outbound.relational_db.repositories.comment_repository import (
    CommentRepository,
)
from app.annotation.core.domain.entities.comment import Comment as CommentEntity
from app.annotation.core.domain.exceptions import CommentNotFoundError
from app.annotation.core.domain.value_objects.comment_content import CommentContent
from app.models import Comment, Organization, OrganizationMember, Project, Task, TaskStatus, User
from app.organization.adapter.outbound.relational_db.repositories.organization_member_repository import (
    OrganizationMemberRepository,
)
from app.project.adapter.outbound.relational_db.repositories.project_repository import (
    ProjectRepository,
)
from app.task.adapter.outbound.relational_db.repositories.task_repository import TaskRepository

pytestmark = pytest.mark.django_db


@pytest.fixture
def author() -> OrganizationMember:
    user = User.objects.create_user(email="ann@example.com", first_name="Ann", last_name="Lee")
    return OrganizationMember.objects.create(organization=Organization.objects.create(name="Acme"), user=user)


@pytest.fixture
def project(author: OrganizationMember) -> Project:
    return Project.objects.create(organization=author.organization, owner=author, name="Alpha")


@pytest.fixture
def task(project: Project) -> Task:
    status = TaskStatus.objects.create(organization=project.organization, name="Todo", category="todo")
    return Task.objects.create(project=project, status=status, title="Task", priority=3)


def test_pages_over_threads_with_all_their_replies(
    author: OrganizationMember,
    project: Project,
    task: Task,
    django_assert_num_queries: DjangoAssertNumQueries,
) -> None:
    first = Comment.objects.create(task=task, author=author, content="first")
    second = Comment.objects.create(task=task, author=author, content="second")
    third = Comment.objects.create(task=task, author=author, content="third")
    replies = [
        Comment.objects.create(task=task, author=author, content=text, parent=second) for text in ("a", "b")
    ]
    Comment.objects.create(task=task, author=author, content="reply", parent=first)
    Comment.objects.create(project=project, author=author, content="project comment")

    with django_assert_num_queries(3):
        page = CommentRepository().get_thread_page(task_id=task.pk, project_id=None, limit=2, offset=1)

    assert page.total == 3
    assert [thread.root.comment.id for thread in page.items] == [second.pk, third.pk]
    assert [reply.comment.id for reply in page.items[0].replies] == [reply.pk for reply in replies]
    assert page.items[1].replies == ()
    assert (page.items[0].root.author_first_name, page.items[0].root.author_last_name) == ("Ann", "Lee")


def test_project_threads_do_not_include_task_comments(
    author: OrganizationMember, project: Project, task: Task
) -> None:
    Comment.objects.create(task=task, author=author, content="task comment")
    comment = Comment.objects.create(project=project, author=author, content="project comment")

    page = CommentRepository().get_thread_page(task_id=None, project_id=project.pk, limit=10, offset=0)

    assert [thread.root.comment.id for thread in page.items] == [comment.pk]


def test_creates_and_reads_a_reply(author: OrganizationMember, task: Task) -> None:
    root = Comment.objects.create(task=task, author=author, content="root")

    created = CommentRepository().create_obj(
        CommentEntity(
            id=None,
            author_id=author.pk,
            content=CommentContent("reply"),
            task_id=task.pk,
            parent_id=root.pk,
        )
    )

    assert created.id is not None
    assert created.created_at is not None
    assert CommentRepository().get_by_id(author.organization_id, created.id) == created
    assert CommentRepository().get_by_id(author.organization_id, created.id + 1) is None


def test_reads_comments_of_tasks_and_projects_only_in_their_organization(
    author: OrganizationMember, project: Project, task: Task
) -> None:
    other_id = Organization.objects.create(name="Other").pk

    for comment in (
        Comment.objects.create(task=task, author=author, content="task"),
        Comment.objects.create(project=project, author=author, content="project"),
    ):
        assert CommentRepository().get_by_id(author.organization_id, comment.pk) is not None
        assert CommentRepository().get_by_id(other_id, comment.pk) is None


def test_updates_the_content_and_its_date(author: OrganizationMember, task: Task) -> None:
    before = CommentMapper.to_entity(Comment.objects.create(task=task, author=author, content="old"))

    updated = CommentRepository().update_content(replace(before, content=CommentContent("new")))

    assert before.id is not None and before.updated_at is not None and updated.updated_at is not None
    assert CommentRepository().get_by_id(author.organization_id, before.id) == updated
    assert (updated.content.value, updated.created_at) == ("new", before.created_at)
    assert updated.updated_at > before.updated_at


def test_does_not_recreate_a_deleted_comment(author: OrganizationMember, task: Task) -> None:
    model = Comment.objects.create(task=task, author=author, content="old")
    comment = CommentMapper.to_entity(model)
    model.delete()

    with pytest.raises(CommentNotFoundError):
        CommentRepository().update_content(comment)
    assert not Comment.objects.exists()


def test_deletes_a_comment_with_its_replies(author: OrganizationMember, task: Task) -> None:
    root = Comment.objects.create(task=task, author=author, content="root")
    Comment.objects.create(task=task, author=author, content="reply", parent=root)
    other = Comment.objects.create(task=task, author=author, content="other")

    CommentRepository().delete_with_replies(root.pk)

    assert list(Comment.objects.all()) == [other]


def test_target_lookups_are_limited_to_the_organization(
    author: OrganizationMember, project: Project, task: Task
) -> None:
    organization_id = author.organization_id
    other_id = Organization.objects.create(name="Other").pk

    assert TaskRepository().exists_in_organization(task.pk, organization_id)
    assert not TaskRepository().exists_in_organization(task.pk, other_id)
    assert ProjectRepository().exists_in_organization(project.pk, organization_id)
    assert not ProjectRepository().exists_in_organization(project.pk, other_id)

    member = OrganizationMemberRepository().get_member_by_user_id(organization_id, author.user_id)
    assert member is not None and member.id == author.pk
    assert OrganizationMemberRepository().get_member_by_user_id(other_id, author.user_id) is None
