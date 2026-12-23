import uuid
from collections.abc import Callable

from app.services.document_service import (
    DocumentService
)

from app.rag.pdf_loader import (
    load_pdf_documents
)

from app.rag.chunker import split_documents

from app.rag.types import (
    ProcessedChunk,
    ProcessedDocument
)
from app.storage.resolver import (
    resolve_document_path
)

class DocumentProcessingService:

    def __init__(self):

        self.document_service = DocumentService()

    def process_document(
        self,
        workspace_id: uuid.UUID,
        document_id: uuid.UUID,
        on_stage: Callable[[str], None] | None = None
    ) -> ProcessedDocument:

        document = (
            self.document_service.get_document(
                workspace_id=workspace_id,
                document_id=document_id
            )
        )

        with resolve_document_path(
        document.storage_path
        ) as file_path:

            pages = load_pdf_documents(

                file_path=file_path,

                original_filename=document.filename
            )

        if on_stage is not None:
            on_stage("chunking")

        chunks = split_documents(pages)

        processed_chunks = []

        for index, chunk in enumerate(chunks):

            chunk_id = uuid.uuid5(
                document.id,
                f"chunk:{index}"
            )

            processed_chunk = ProcessedChunk(

                id=chunk_id,

                workspace_id=workspace_id,

                document_id=document.id,

                vector_id=str(chunk_id),

                chunk_index=index,

                page_number=(
                    chunk.metadata["page"] + 1
                ),

                source=document.filename,

                content=chunk.page_content,

                start_index=chunk.metadata.get(
                    "start_index"
                )
            )

            processed_chunks.append(
                processed_chunk
            )

        return ProcessedDocument(

            workspace_id=workspace_id,

            document_id=document.id,

            filename=document.filename,

            page_count=len(pages),

            chunks=tuple(processed_chunks)
        )