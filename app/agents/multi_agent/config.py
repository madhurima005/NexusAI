import uuid

from app.core.config import settings

from app.rag.retrieval.types import (
    RetrievalStrategy
)


def build_multi_agent_config(

    workspace_id: uuid.UUID,

    conversation_id: uuid.UUID,

    strategy: RetrievalStrategy = (
        RetrievalStrategy.DENSE
    )

) -> dict:

    workspace_id = uuid.UUID(
        str(workspace_id)
    )

    conversation_id = uuid.UUID(
        str(conversation_id)
    )

    strategy = RetrievalStrategy(strategy)

    return {

        "configurable": {

            "thread_id": (
                f"{workspace_id}:{conversation_id}"
            ),

            "workspace_id": str(workspace_id),

            "retrieval_strategy": strategy.value
        },

        "recursion_limit": (
            settings.MULTI_AGENT_RECURSION_LIMIT
        )
    }