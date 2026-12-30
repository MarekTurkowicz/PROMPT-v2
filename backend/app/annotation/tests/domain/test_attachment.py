import pytest

from app.annotation.core.domain.constants import ATTACHMENT_NAME_MAX_LENGTH, MAX_ATTACHMENT_SIZE
from app.annotation.core.domain.entities.attachment import Attachment
from app.annotation.core.domain.exceptions import (
    InvalidAttachmentNameError,
    InvalidAttachmentTargetError,
    InvalidAttachmentTypeError,
    InvalidFileSizeError,
)
from app.annotation.core.domain.value_objects.file_size import FileSize
from app.annotation.core.domain.value_objects.upload import Upload


@pytest.mark.parametrize(
    ("name", "mime_type"),
    [("a.pdf", "application/pdf"), ("Zdjęcie 1.JPG", "image/jpeg"), ("archive.tar.csv", "text/csv")],
)
def test_type_comes_from_the_extension(name: str, mime_type: str) -> None:
    assert Upload(name, FileSize(1)).mime_type == mime_type


@pytest.mark.parametrize("name", ["run.exe", "page.html", "image.svg", "pdf", "a.pdf.exe", "a."])
def test_rejects_disallowed_type(name: str) -> None:
    with pytest.raises(InvalidAttachmentTypeError):
        Upload(name, FileSize(1))


@pytest.mark.parametrize("name", ["", "a" * ATTACHMENT_NAME_MAX_LENGTH + ".pdf"])
def test_rejects_invalid_name(name: str) -> None:
    with pytest.raises(InvalidAttachmentNameError):
        Upload(name, FileSize(1))


def test_size_limit_is_inclusive() -> None:
    Upload("a.pdf", FileSize(MAX_ATTACHMENT_SIZE))
    with pytest.raises(InvalidFileSizeError):
        Upload("a.pdf", FileSize(MAX_ATTACHMENT_SIZE + 1))


@pytest.mark.parametrize(
    ("task_id", "comment_id", "expense_id"), [(None, None, None), (1, 2, None), (1, None, 2), (1, 2, 3)]
)
def test_belongs_to_exactly_one_object(
    task_id: int | None, comment_id: int | None, expense_id: int | None
) -> None:
    with pytest.raises(InvalidAttachmentTargetError):
        Attachment(
            id=None,
            uploaded_by_id=1,
            file_key="attachments/a.pdf",
            original_name="a.pdf",
            mime_type="application/pdf",
            size=FileSize(1),
            task_id=task_id,
            comment_id=comment_id,
            expense_id=expense_id,
        )
