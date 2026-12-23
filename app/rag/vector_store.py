import os
import uuid

from pathlib import Path
from app.storage.s3 import S3Storage

from filelock import FileLock

from langchain_community.vectorstores import FAISS

from langchain_core.documents import (
    Document as LangChainDocument
)

from app.core.config import settings

from app.rag.embeddings import get_embeddings

from app.rag.types import ProcessedDocument


class WorkspaceVectorStore:

    def __init__(self, embeddings=None):

        self.base_path = Path(
            settings.VECTOR_STORAGE_PATH
        ).resolve()

        self.base_path.mkdir(
            parents=True,
            exist_ok=True
        )

        self.embeddings = (
            embeddings
            if embeddings is not None
            else get_embeddings()
        )

        self.storage_backend = settings.STORAGE_BACKEND

        if self.storage_backend not in ("local", "s3"):

            raise ValueError(
                "Unsupported storage backend."
            )

        self.cloud_storage = (
            S3Storage()
            if self.storage_backend == "s3"
            else None
        )

    def _get_workspace_path(
        self,
        workspace_id: uuid.UUID
    ) -> Path:

        workspace_path = (
            self.base_path / str(workspace_id)
        )

        workspace_path.mkdir(
            parents=True,
            exist_ok=True
        )

        return workspace_path
    def _get_index_key(
        self,
        workspace_id: uuid.UUID
    ) -> str:

        return f"vectors/{workspace_id}/index.bin"

    def _get_lock(
        self,
        workspace_id: uuid.UUID
    ) -> FileLock:

        workspace_path = self._get_workspace_path(
            workspace_id
        )

        return FileLock(
            str(workspace_path / "index.lock"),
            timeout=120
        )

    def _load(
        self,
        workspace_id: uuid.UUID
    ) -> FAISS | None:

        if self.storage_backend == "s3":

            key = self._get_index_key(
                workspace_id
            )

            if not self.cloud_storage.exists(key):

                return None

            serialized = self.cloud_storage.read(key)

        else:

            workspace_path = self._get_workspace_path(
                workspace_id
            )

            index_path = workspace_path / "index.bin"

            if not index_path.exists():

                return None

            serialized = index_path.read_bytes()

        return FAISS.deserialize_from_bytes(

            serialized=serialized,

            embeddings=self.embeddings,

            allow_dangerous_deserialization=True
        )

    def _save(
        self,
        workspace_id: uuid.UUID,
        vector_store: FAISS
    ) -> None:

        serialized = vector_store.serialize_to_bytes()

        # Cloud storage
        if self.storage_backend == "s3":

            key = self._get_index_key(
                workspace_id
            )

            self.cloud_storage.write(
                key=key,
                data=serialized
            )

            return

        # Local storage
        workspace_path = self._get_workspace_path(
            workspace_id
        )

        index_path = workspace_path / "index.bin"

        temporary_path = (
            workspace_path /
            f"index-{uuid.uuid4()}.tmp"
        )

        try:

            with temporary_path.open("wb") as file:

                file.write(serialized)

                file.flush()

                os.fsync(file.fileno())

            os.replace(
                temporary_path,
                index_path
            )

        finally:

            temporary_path.unlink(
                missing_ok=True
            )

    def get_vector_store(
    self,
    workspace_id: uuid.UUID
    ) -> FAISS | None:

        with self._get_lock(workspace_id):

            return self._load(workspace_id)

    def count_vectors(
        self,
        workspace_id: uuid.UUID
    ) -> int:

        with self._get_lock(workspace_id):

            vector_store = self._load(
                workspace_id
            )

            if vector_store is None:

                return 0

            return vector_store.index.ntotal

    def delete_vectors(
        self,
        workspace_id: uuid.UUID,
        vector_ids: list[str]
    ) -> int:

        with self._get_lock(workspace_id):

            vector_store = self._load(
                workspace_id
            )

            if vector_store is None:

                return 0

            stored_ids = set(
                vector_store
                .index_to_docstore_id
                .values()
            )

            existing_ids = list(
                stored_ids.intersection(vector_ids)
            )

            if existing_ids:

                vector_store.delete(
                    ids=existing_ids
                )

                self._save(
                    workspace_id,
                    vector_store
                )

            return len(existing_ids)

    def add_document(
        self,
        processed_document: ProcessedDocument
    ) -> int:

        workspace_id = processed_document.workspace_id

        documents = []
        vector_ids = []

        for chunk in processed_document.chunks:

            if (
                chunk.workspace_id != workspace_id
                or chunk.document_id != processed_document.document_id
            ):
                raise ValueError("Invalid chunk ownership.")

            document = LangChainDocument(
                page_content=chunk.content,
                metadata={
                    "workspace_id": str(chunk.workspace_id),
                    "document_id": str(chunk.document_id),
                    "chunk_id": str(chunk.id),
                    "vector_id": chunk.vector_id,
                    "source": chunk.source,
                    "page": chunk.page_number - 1,
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index,
                    "start_index": chunk.start_index
                }
            )

            documents.append(document)
            vector_ids.append(chunk.vector_id)

        if not documents:
            raise ValueError("Document has no chunks.")

        if len(set(vector_ids)) != len(vector_ids):
            raise ValueError("Duplicate vector IDs.")

        with self._get_lock(workspace_id):

            vector_store = self._load(workspace_id)

            if vector_store is None:

                vector_store = FAISS.from_documents(
                    documents=documents,
                    embedding=self.embeddings,
                    ids=vector_ids
                )

            else:

                existing_ids = []

                for vector_id in (
                    vector_store.index_to_docstore_id.values()
                ):

                    existing_document = (
                        vector_store.docstore.search(vector_id)
                    )

                    if not isinstance(
                        existing_document,
                        LangChainDocument
                    ):
                        raise RuntimeError(
                            "Inconsistent FAISS docstore."
                        )

                    if (
                        existing_document.metadata.get("document_id")
                        == str(processed_document.document_id)
                    ):
                        existing_ids.append(vector_id)

                if existing_ids:
                    vector_store.delete(ids=existing_ids)

                vector_store.add_documents(
                    documents=documents,
                    ids=vector_ids
                )

            self._save(workspace_id, vector_store)

            return vector_store.index.ntotal

    def delete_document_vectors(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID
    ) -> int:

        with self._get_lock(workspace_id):

            vector_store = self._load(
                workspace_id
            )

            if vector_store is None:

                return 0

            vector_ids = []

            for vector_id in (
                vector_store.index_to_docstore_id.values()
            ):

                document = vector_store.docstore.search(
                    vector_id
                )

                if not isinstance(
                    document,
                    LangChainDocument
                ):

                    raise RuntimeError(
                        "Inconsistent FAISS docstore."
                    )

                metadata = document.metadata

                if (
                    metadata.get("workspace_id")
                    == str(workspace_id)

                    and metadata.get("document_id")
                    == str(document_id)
                ):

                    vector_ids.append(vector_id)

            if not vector_ids:

                return 0

            vector_store.delete(
                ids=vector_ids
            )

            self._save(
                workspace_id,
                vector_store
            )

            return len(vector_ids)