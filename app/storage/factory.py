from app.core.config import settings

from app.storage.local_storage import LocalStorage

from app.storage.s3_document_storage import (
    S3DocumentStorage
)


def get_document_storage():

    if settings.STORAGE_BACKEND == "local":

        return LocalStorage()

    if settings.STORAGE_BACKEND == "s3":

        return S3DocumentStorage()

    raise ValueError(
        "Unsupported storage backend."
    )