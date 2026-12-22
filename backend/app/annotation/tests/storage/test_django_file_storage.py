import re
from io import BytesIO
from pathlib import Path

import pytest
from pytest_django.fixtures import Settings

from app.annotation.adapter.outbound.file_storage.django_file_storage import DjangoFileStorage
from app.annotation.core.domain.exceptions import StoredFileNotFoundError


@pytest.fixture(autouse=True)
def media_root(settings: Settings, tmp_path: Path) -> Path:
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


def test_saves_under_a_random_relative_key(media_root: Path) -> None:
    storage = DjangoFileStorage()

    first = storage.save(BytesIO(b"one"), "pdf")
    second = storage.save(BytesIO(b"two"), "pdf")

    assert re.fullmatch(r"attachments/\d{4}/\d{2}/[0-9a-f]{32}\.pdf", first)
    assert first != second
    assert (media_root / first).read_bytes() == b"one"


def test_opens_and_deletes() -> None:
    storage = DjangoFileStorage()
    key = storage.save(BytesIO(b"content"), "txt")

    with storage.open(key) as content:
        assert content.read() == b"content"

    storage.delete(key)
    storage.delete(key)
    with pytest.raises(StoredFileNotFoundError):
        storage.open(key)
