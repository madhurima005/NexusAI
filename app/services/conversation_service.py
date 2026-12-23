import uuid

from langchain_core.messages import HumanMessage
from langchain_core.messages import AIMessageChunk

from collections.abc import Iterator

from app.db.session import SessionLocal

from app.core.exceptions import (
    NotFoundError,
    ValidationError
)

from app.repositories.conversation_repository import (
    ConversationRepository
)

from app.repositories.workspace_repository import (
    WorkspaceRepository
)

from app.rag.retrieval.types import (
    RetrievalStrategy
)

from app.agents.graph import get_agent
from app.agents.multi_agent.graph import get_multi_agent
from app.agents.multi_agent.config import build_multi_agent_config
from app.core.conversation_lock import conversation_lock

class ConversationService:

    def __init__(self, agent=None):

        self.agent = agent

    def _update_conversation_metadata(self, workspace_id, conversation_id, message):
        with SessionLocal.begin() as session:
            repository = ConversationRepository(session)
            conversation = repository.get_by_id(workspace_id, conversation_id)

            if conversation is None:
                return

            if conversation.title == "New Conversation":
                title = " ".join(message.split())
                if len(title) > 50:
                    title = title[:47].rstrip() + "..."
                if title:
                    conversation.title = title

            repository.touch(conversation)

    def create_conversation(
        self,
        workspace_id: uuid.UUID,
        title: str = "New Conversation"
    ):

        title = title.strip()

        if not title or len(title) > 255:

            raise ValidationError(
                "Invalid conversation title."
            )

        with SessionLocal.begin() as session:

            workspace_repo = WorkspaceRepository(
                session
            )

            workspace = workspace_repo.get_by_id(
                workspace_id
            )

            if workspace is None:

                raise NotFoundError(
                    "Workspace not found."
                )

            repository = ConversationRepository(
                session
            )

            return repository.create(
                workspace_id=workspace_id,
                title=title
            )
    def get_conversation(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID
    ):

        with SessionLocal() as session:

            repository = ConversationRepository(
                session
            )

            conversation = repository.get_by_id(
                workspace_id,
                conversation_id
            )

            if conversation is None:

                raise NotFoundError(
                    "Conversation not found."
                )

            return conversation

    def list_conversations(
        self,
        workspace_id: uuid.UUID
    ):

        with SessionLocal() as session:

            workspace_repo = WorkspaceRepository(
                session
            )

            if workspace_repo.get_by_id(
                workspace_id
            ) is None:

                raise NotFoundError(
                    "Workspace not found."
                )

            repository = ConversationRepository(
                session
            )

            return repository.list_by_workspace(
                workspace_id
            )
    def _build_config(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        strategy: RetrievalStrategy
    ):

        self.get_conversation(
            workspace_id,
            conversation_id
        )

        try:

            strategy = RetrievalStrategy(strategy)

        except ValueError:

            raise ValidationError(
                "Unsupported retrieval strategy."
            )

        thread_id = (
            f"{workspace_id}:{conversation_id}"
        )

        return {

            "configurable": {

                "thread_id": thread_id,

                "workspace_id": str(workspace_id),

                "retrieval_strategy": strategy.value
            },

            "recursion_limit": 20
        }

    def _get_agent(self):

        if self.agent is not None:

            return self.agent

        return get_agent()

    def send_message(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        message: str,
        strategy: RetrievalStrategy = (
            RetrievalStrategy.DENSE
        )
    ):

        message = message.strip()

        if not message:

            raise ValidationError(
                "Message cannot be empty."
            )

        config = self._build_config(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            strategy=strategy
        )

        result = self._get_agent().invoke(

            {
                "messages": [
                    HumanMessage(content=message)
                ]
            },

            config=config
        )

        self._update_conversation_metadata(
            workspace_id, conversation_id, message
        )

        return result["messages"][-1]
    def get_history(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID
    ):

        config = self._build_config(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            strategy=RetrievalStrategy.DENSE
        )

        state = self._get_agent().get_state(
            config
        )

        return state.values.get(
            "messages",
            []
        )

    def stream_message(
        self,
        workspace_id: uuid.UUID,
        conversation_id: uuid.UUID,
        message: str,
        strategy: RetrievalStrategy = (
            RetrievalStrategy.DENSE
        )
    ) -> Iterator[str]:

        message = message.strip()

        if not message:

            raise ValidationError(
                "Message cannot be empty."
            )

        config = self._build_config(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            strategy=strategy
        )

        for chunk, metadata in self._get_agent().stream(

            {
                "messages": [
                    HumanMessage(content=message)
                ]
            },

            config=config,

            stream_mode="messages"
        ):

            if metadata.get("langgraph_node") != "chat_node":

                continue

            if not isinstance(
                chunk,
                AIMessageChunk
            ):

                continue

            if isinstance(chunk.content, str):

                if chunk.content:

                    yield chunk.content

            elif isinstance(chunk.content, list):

                for block in chunk.content:

                    if isinstance(block, str):

                        yield block

                    elif (
                        isinstance(block, dict)
                        and block.get("type") == "text"
                    ):

                        yield block.get("text", "")

        self._update_conversation_metadata(
            workspace_id, conversation_id, message
        )

    def _build_multi_agent_config(
        self,
        workspace_id,
        conversation_id,
        strategy=RetrievalStrategy.DENSE
    ):
        self.get_conversation(
            workspace_id,
            conversation_id
        )

        return build_multi_agent_config(
            workspace_id=workspace_id,
            conversation_id=conversation_id,
            strategy=strategy
        )

    def send_multi_agent_message(
        self,
        workspace_id,
        conversation_id,
        message: str,
        strategy=RetrievalStrategy.DENSE
    ):
        if not message or not message.strip():
            raise ValidationError("Message cannot be empty.")

        config = self._build_multi_agent_config(
            workspace_id,
            conversation_id,
            strategy
        )

        agent = get_multi_agent()

        result = agent.invoke(
            {
                "messages": [
                    HumanMessage(content=message.strip())
                ]
            },
            config=config
        )

        self._update_conversation_metadata(
            workspace_id, conversation_id, message
        )

        verification = result.get("verification") or {}

        return {
            "conversation_id": str(conversation_id),
            "answer": result["final_answer"],
            "termination_reason": result.get("termination_reason"),
            "metrics": {
                "completed_agents": result.get("completed_agents", []),
                "research_queries": result.get("research_queries", []),
                "evidence_count": len(result.get("evidence", [])),
                "step_count": result.get("step_count", 0),
                "revision_count": result.get("revision_count", 0),
                "groundedness_score": verification.get("groundedness_score"),
                "approved": verification.get("approved", False)
            }
        }

    def get_multi_agent_history(
        self,
        workspace_id,
        conversation_id
    ):
        config = self._build_multi_agent_config(
            workspace_id,
            conversation_id
        )

        agent = get_multi_agent()

        snapshot = agent.get_state(config)

        return snapshot.values.get("messages", [])

    def get_multi_agent_status(
        self,
        workspace_id,
        conversation_id
    ):
        config = self._build_multi_agent_config(
            workspace_id,
            conversation_id
        )

        snapshot = get_multi_agent().get_state(config)

        state = snapshot.values

        return {
            "conversation_id": str(conversation_id),
            "has_checkpoint": bool(state),
            "has_pending_nodes": bool(snapshot.next),
            "pending_nodes": list(snapshot.next),
            "completed_agents": state.get("completed_agents", []),
            "research_status": state.get("research_status"),
            "analysis_status": state.get("analysis_status"),
            "verification_status": state.get("verification_status"),
            "termination_reason": state.get("termination_reason"),
            "step_count": state.get("step_count", 0),
            "revision_count": state.get("revision_count", 0)
        }

    def stream_multi_agent_message(
        self,
        workspace_id,
        conversation_id,
        message,
        strategy=RetrievalStrategy.DENSE
    ):
        if not message or not message.strip():
            raise ValidationError("Message cannot be empty.")

        config = self._build_multi_agent_config(
            workspace_id,
            conversation_id,
            strategy
        )

        agent = get_multi_agent()

        with conversation_lock(conversation_id):

            yield {
                "event": "started",
                "data": {
                    "conversation_id": str(conversation_id)
                }
            }

            for update in agent.stream(
                {
                    "messages": [
                        HumanMessage(content=message.strip())
                    ]
                },
                config=config,
                stream_mode="updates"
            ):
                for node_name, node_output in update.items():

                    if node_name == "initialize":
                        continue

                    yield {
                        "event": "progress",
                        "data": {
                            "agent": node_name,
                            "status": "completed"
                        }
                    }

            result = agent.get_state(config).values

            self._update_conversation_metadata(
                workspace_id, conversation_id, message
            )

            verification = result.get("verification") or {}

            yield {
                "event": "completed",
                "data": {
                    "conversation_id": str(conversation_id),
                    "answer": result["final_answer"],
                    "termination_reason": result.get(
                        "termination_reason"
                    ),
                    "metrics": {
                        "completed_agents": result.get(
                            "completed_agents", []
                        ),
                        "research_queries": result.get(
                            "research_queries", []
                        ),
                        "evidence_count": len(
                            result.get("evidence", [])
                        ),
                        "step_count": result.get("step_count", 0),
                        "revision_count": result.get(
                            "revision_count", 0
                        ),
                        "groundedness_score": verification.get(
                            "groundedness_score"
                        ),
                        "approved": verification.get(
                            "approved", False
                        )
                    }
                }
            }
