import uuid

from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

from app.rag.retrieval.types import RetrievalStrategy


class ConversationCreate(BaseModel):
    title: str = Field(
        default="New Conversation",
        min_length=1,
        max_length=255
    )


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workspace_id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


class MessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=10000)
    strategy: RetrievalStrategy = RetrievalStrategy.DENSE


class MessageResponse(BaseModel):
    role: str
    content: str


class ExecutionMetrics(BaseModel):
    completed_agents: list[str]
    research_queries: list[str]
    evidence_count: int
    step_count: int
    revision_count: int
    groundedness_score: float | None = None
    approved: bool


class AgentResponse(BaseModel):
    conversation_id: uuid.UUID
    answer: str
    termination_reason: str | None = None
    metrics: ExecutionMetrics