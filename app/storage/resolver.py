from contextlib import contextmanager

from pathlib import Path

from tempfile import TemporaryDirectory

from app.core.config import settings

from app.storage.s3_document_storage import (
    S3DocumentStorage
)


@contextmanager
def resolve_document_path(storage_path: str):

    if settings.STORAGE_BACKEND == "local":

        yield storage_path

        return

    if settings.STORAGE_BACKEND != "s3":

        raise ValueError(
            "Unsupported storage backend."
        )

    storage = S3DocumentStorage()

    file_bytes = storage.read_document(
        storage_path
    )

    with TemporaryDirectory() as directory:

        temporary_path = (
            Path(directory) / "document.pdf"
        )

        temporary_path.write_bytes(file_bytes)

        del file_bytes

        yield str(temporary_path)