import uuid

from app.core.config import settings
from app.core.exceptions import ValidationError
from app.db.session import SessionLocal
from dataclasses import replace

from langchain_core.documents import (
    Document as LangChainDocument
)

from app.repositories.chunk_repository import (
    ChunkRepository
)

from app.services.workspace_service import (
    WorkspaceService
)

from app.rag.vector_store import WorkspaceVectorStore

from app.rag.retrieval.types import (
    RetrievedChunk,
    RetrievalStrategy
)

from app.rag.retrieval.dense import (
    retrieve_dense_candidates
)

from app.rag.retrieval.mmr import (
    retrieve_mmr_candidates
)

from app.rag.retrieval.sparse import (
    get_indexed_documents,
    retrieve_sparse_candidates
)

from app.rag.retrieval.hybrid import (
    reciprocal_rank_fusion
)

from app.rag.retrieval.reranker import (
    rerank_candidates
)


class RetrievalService:

    def __init__(self, vector_store=None):

        self.workspace_service = WorkspaceService()

        self.vector_store = (
            vector_store
            if vector_store is not None
            else WorkspaceVectorStore()
        )

    def _validate_candidates(
        self,
        workspace_id,
        candidates
    ):

        valid_candidates = []

        for document, score in candidates:

            metadata = document.metadata

            if metadata.get("workspace_id") != str(
                workspace_id
            ):
                continue

            vector_id = metadata.get("vector_id")

            if not vector_id:
                continue

            valid_candidates.append(
                (vector_id, document, score)
            )

        vector_ids = [
            vector_id
            for vector_id, _, _ in valid_candidates
        ]

        validated = []

        seen = set()

        with SessionLocal() as session:

            repository = ChunkRepository(session)

            records = (
                repository.get_indexed_chunks_by_vector_ids(
                    workspace_id=workspace_id,
                    vector_ids=vector_ids
                )
            )

            for vector_id, document, score in valid_candidates:

                if vector_id in seen:
                    continue

                record = records.get(vector_id)

                if record is None:
                    continue

                chunk, filename = record

                if document.metadata.get("chunk_id") != str(
                    chunk.id
                ):
                    continue

                if document.metadata.get("document_id") != str(
                    chunk.document_id
                ):
                    continue

                if document.page_content != chunk.content:
                    continue

                validated.append(
                    RetrievedChunk(
                        chunk_id=chunk.id,
                        workspace_id=workspace_id,
                        document_id=chunk.document_id,
                        vector_id=chunk.vector_id,
                        source=filename,
                        page_number=chunk.page_number,
                        chunk_index=chunk.chunk_index,
                        content=chunk.content,
                        score=float(score),
                        strategy=""
                    )
                )

                seen.add(vector_id)

        return validated

    def _get_valid_sparse_documents(
        self,
        workspace_id,
        store
    ):

        documents = get_indexed_documents(store)

        validated = self._validate_candidates(
            workspace_id,
            [
                (document, 0.0)
                for document in documents
            ]
        )

        valid_ids = {
            chunk.vector_id
            for chunk in validated
        }

        return [
            document
            for document in documents
            if document.metadata.get("vector_id")
            in valid_ids
        ]

    def _retrieve_candidates(
        self,
        workspace_id,
        store,
        query,
        strategy,
        candidate_k,
        max_distance
    ):

        if strategy == RetrievalStrategy.DENSE:

            return retrieve_dense_candidates(
                vector_store=store,
                query=query,
                candidate_k=candidate_k,
                max_distance=max_distance
            )

        if strategy == RetrievalStrategy.MMR:

            return retrieve_mmr_candidates(
                vector_store=store,
                query=query,
                candidate_k=candidate_k,
                max_chunks=candidate_k,
                max_distance=max_distance,
                lambda_mult=settings.MMR_LAMBDA
            )

        if strategy == RetrievalStrategy.BM25:

            documents = self._get_valid_sparse_documents(
                workspace_id,
                store
            )

            return retrieve_sparse_candidates(
                documents=documents,
                query=query,
                candidate_k=candidate_k
            )

        if strategy in (
            RetrievalStrategy.HYBRID,
            RetrievalStrategy.RERANKED
        ):

            dense_results = retrieve_dense_candidates(
                vector_store=store,
                query=query,
                candidate_k=settings.HYBRID_DENSE_K,
                max_distance=max_distance
            )

            documents = self._get_valid_sparse_documents(
                workspace_id,
                store
            )

            sparse_results = retrieve_sparse_candidates(
                documents=documents,
                query=query,
                candidate_k=settings.HYBRID_SPARSE_K
            )

            return reciprocal_rank_fusion(
                dense_results=dense_results,
                sparse_results=sparse_results,
                rrf_constant=settings.RRF_CONSTANT,
                dense_weight=settings.DENSE_WEIGHT,
                sparse_weight=settings.SPARSE_WEIGHT
            )

        raise ValidationError(
            "Unsupported retrieval strategy."
        )
    def retrieve(
        self,
        workspace_id: uuid.UUID,
        query: str,
        candidate_k: int = settings.RETRIEVAL_CANDIDATE_K,
        max_chunks: int = settings.MAX_CONTEXT_CHUNKS,
        max_distance: float = settings.MAX_L2_DISTANCE,
        strategy: RetrievalStrategy = RetrievalStrategy.DENSE
    ) -> list[RetrievedChunk]:

        if not query.strip():
            raise ValidationError("Query cannot be empty.")

        if candidate_k <= 0 or max_chunks <= 0:
            raise ValidationError("Invalid retrieval limits.")

        if max_distance < 0:
            raise ValidationError("Invalid distance threshold.")

        try:
            strategy = RetrievalStrategy(strategy)
        except ValueError:
            raise ValidationError(
                "Unsupported retrieval strategy."
            )
        if (
        strategy == RetrievalStrategy.RERANKED
        and not settings.ENABLE_RERANKER
    ):
            raise ValidationError(
                "Reranked retrieval is unavailable "
                "in this deployment."
            )

        self.workspace_service.get_workspace(
            workspace_id
        )

        store = self.vector_store.get_vector_store(
            workspace_id
        )

        if store is None:
            return []

        candidates = self._retrieve_candidates(
            workspace_id=workspace_id,
            store=store,
            query=query,
            strategy=strategy,
            candidate_k=candidate_k,
            max_distance=max_distance
        )

        validated = self._validate_candidates(
            workspace_id,
            candidates
        )

        if strategy == RetrievalStrategy.RERANKED:

            validated = validated[
                :settings.RERANK_CANDIDATE_K
            ]

            rerank_input = [

                (
                    LangChainDocument(
                        page_content=chunk.content,
                        metadata={
                            "vector_id": chunk.vector_id
                        }
                    ),
                    chunk.score
                )

                for chunk in validated
            ]

            reranked = rerank_candidates(
                query=query,
                candidates=rerank_input,
                max_chunks=max_chunks,
                min_score=settings.MIN_RERANK_SCORE
            )

            chunk_map = {
                chunk.vector_id: chunk
                for chunk in validated
            }

            return [

                replace(
                    chunk_map[
                        document.metadata["vector_id"]
                    ],
                    score=score,
                    strategy=strategy.value
                )

                for document, score in reranked
            ]

        return [

            replace(
                chunk,
                strategy=strategy.value
            )

            for chunk in validated[:max_chunks]
        ]