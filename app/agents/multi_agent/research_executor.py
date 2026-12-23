import uuid
import logging
from dataclasses import dataclass, field
from functools import lru_cache

from langchain_core.runnables import RunnableConfig

from app.core.config import settings

from app.services.retrieval_service import (
    RetrievalService
)

from app.rag.retrieval.types import (
    RetrievalStrategy,
    RetrievedChunk
)

from app.agents.multi_agent.schemas import (
    ResearchQuery
)

logger = logging.getLogger(__name__)

@lru_cache(maxsize=1)
def get_retrieval_service():

    return RetrievalService()

def get_research_config(
    config: RunnableConfig
) -> tuple[uuid.UUID, RetrievalStrategy]:

    configurable = config.get(
        "configurable", {}
    )

    raw_workspace_id = configurable.get(
        "workspace_id"
    )

    if not raw_workspace_id:

        raise ValueError(
            "No workspace selected."
        )

    try:

        workspace_id = uuid.UUID(
            str(raw_workspace_id)
        )

    except (ValueError, TypeError):

        raise ValueError(
            "Invalid workspace ID."
        )

    raw_strategy = configurable.get(

        "retrieval_strategy",

        RetrievalStrategy.DENSE.value
    )

    try:

        strategy = RetrievalStrategy(
            raw_strategy
        )

    except ValueError:

        raise ValueError(
            "Invalid retrieval strategy."
        )

    return workspace_id, strategy

@dataclass
class ResearchExecutionResult:

    result_groups: list[list[RetrievedChunk]] = field(
        default_factory=list
    )

    attempted_queries: list[str] = field(
        default_factory=list
    )

    successful_queries: list[str] = field(
        default_factory=list
    )

    failed_queries: list[str] = field(
        default_factory=list
    )

def execute_research_queries(
    queries: list[ResearchQuery],
    config: RunnableConfig,
    retrieval_service=None
) -> ResearchExecutionResult:

    workspace_id, strategy = (
        get_research_config(config)
    )

    service = (

        retrieval_service

        if retrieval_service is not None

        else get_retrieval_service()
    )

    result = ResearchExecutionResult()

    for item in queries[:settings.MAX_RESEARCH_QUERIES]:

        query = item.query

        result.attempted_queries.append(
            query
        )

        try:

            chunks = service.retrieve(

                workspace_id=workspace_id,

                query=query,

                strategy=strategy,

                max_chunks=settings.MAX_CONTEXT_CHUNKS
            )

            valid_chunks = [

                chunk

                for chunk in chunks

                if chunk.workspace_id == workspace_id
            ]

            result.result_groups.append(
                valid_chunks
            )

            result.successful_queries.append(
                query
            )

            logger.info(

                "Research retrieval: "
                "workspace=%s strategy=%s chunks=%s",

                workspace_id,

                strategy.value,

                len(valid_chunks)
            )

        except Exception:

            logger.exception(
                "Research retrieval failed."
            )

            result.failed_queries.append(
                query
            )

    return result

