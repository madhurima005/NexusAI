import uuid

from app.storage.s3 import S3Storage


class S3DocumentStorage:

    def __init__(self):

        self.storage = S3Storage()

    def save_document(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        file_bytes: bytes
    ) -> str:

        key = (
            f"documents/{workspace_id}/"
            f"{document_id}.pdf"
        )

        self.storage.write(
            key=key,
            data=file_bytes
        )

        return key

    def read_document(
        self,
        storage_path: str
    ) -> bytes:

        return self.storage.read(storage_path)

    def delete_document(
        self,
        storage_path: str
    ) -> None:

        self.storage.delete(storage_path)