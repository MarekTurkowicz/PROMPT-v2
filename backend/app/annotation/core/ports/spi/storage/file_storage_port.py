from typing import BinaryIO, Protocol


class FileStoragePort(Protocol):
    def save(self, content: BinaryIO, extension: str) -> str:
        """Store the content under a new random key and return the key."""

    def open(self, key: str) -> BinaryIO:
        """Raises StoredFileNotFoundError when there is no such file."""

    def delete(self, key: str) -> None:
        """Never raises: the data is already saved, so a leftover file is only logged."""
