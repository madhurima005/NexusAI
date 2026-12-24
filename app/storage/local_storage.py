import uuid

from pathlib import Path

from app.core.config import settings


class LocalStorage:

    def __init__(self):

        self.base_path = Path(
            settings.DOCUMENT_STORAGE_PATH
        ).resolve()

        self.base_path.mkdir(
            parents=True,
            exist_ok=True
        )

    def save_document(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        file_bytes: bytes
    ) -> str:

        workspace_path = (
            self.base_path / str(workspace_id)
        )

        workspace_path.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path = (
            workspace_path /
            f"{document_id}.pdf"
        )

        try:

            with file_path.open("xb") as file:

                try:

                    file.write(file_bytes)

                except Exception:

                    file.close()

                    file_path.unlink(missing_ok=True)

                    raise

        except FileExistsError:

            raise

        return str(file_path)

    def read_document(
        self,
        storage_path: str
    ) -> bytes:

        file_path = self._validate_path(
            storage_path
        )

        return file_path.read_bytes()

    def delete_document(
        self,
        storage_path: str
    ) -> None:

        file_path = self._validate_path(
            storage_path
        )

        file_path.unlink(missing_ok=True)

    def _validate_path(
        self,
        storage_path: str
    ) -> Path:

        file_path = Path(
            storage_path
        ).resolve()

        if not file_path.is_relative_to(
            self.base_path
        ):

            raise ValueError(
                "Invalid document storage path."
            )

        return file_path