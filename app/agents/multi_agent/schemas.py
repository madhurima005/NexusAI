from typing import Literal

from pydantic import BaseModel, Field


AgentName = Literal[
    "research",
    "analysis",
    "verification",
    "finish"
]


TaskType = Literal[
    "general",
    "research",
    "comparison",
    "summarization",
    "analysis"
]


class SupervisorDecision(BaseModel):

    task_type: TaskType

    next_agent: AgentName

    instructions: str = Field(
        description="Instructions for the next agent"
    )

    decision_summary: str = Field(
        description="Brief explanation of the routing decision"
    )


class Evidence(BaseModel):

    evidence_id: str

    source: str

    document_id: str

    chunk_id: str

    page_number: int = Field(ge=1)

    content: str

    retrieval_score: float

    retrieval_strategy: str


class Claim(BaseModel):

    statement: str = Field(
        min_length=1,
        max_length=2000,
        description=(
            "An independently verifiable "
            "factual statement"
        )
    )

    evidence_ids: list[str] = Field(
        min_length=1,
        description="Supporting evidence IDs"
    )


class EvidenceConflict(BaseModel):

    description: str = Field(
        min_length=1,
        max_length=2000
    )

    evidence_ids: list[str] = Field(
        min_length=2
    )


class AnalysisResult(BaseModel):

    summary: str = Field(
        min_length=1,
        max_length=3000
    )

    claims: list[Claim] = Field(
        default_factory=list,
        max_length=15
    )

    conflicts: list[EvidenceConflict] = Field(
        default_factory=list,
        max_length=10
    )

    limitations: list[str] = Field(
        default_factory=list,
        max_length=10
    )

    sufficient_evidence: bool = Field(
        description=(
            "Whether the evidence is sufficient "
            "to answer the user's question"
        )
    )

ClaimVerdict = Literal[
    "supported",
    "partially_supported",
    "unsupported",
    "contradicted"
]


class ClaimAssessment(BaseModel):

    claim_index: int = Field(ge=1)

    verdict: ClaimVerdict

    explanation: str = Field(
        min_length=1,
        max_length=2000
    )

    supporting_evidence_ids: list[str] = Field(
        default_factory=list
    )


class ConflictAssessment(BaseModel):

    conflict_index: int = Field(ge=1)

    valid: bool

    explanation: str = Field(
        min_length=1,
        max_length=2000
    )


class VerificationAssessment(BaseModel):

    claim_assessments: list[ClaimAssessment] = Field(
        default_factory=list
    )

    conflict_assessments: list[ConflictAssessment] = Field(
        default_factory=list
    )

    feedback: str

    summary_grounded: bool

class VerificationResult(BaseModel):

    approved: bool

    groundedness_score: float = Field(
        ge=0,
        le=1
    )

    unsupported_claims: list[str] = Field(
        default_factory=list
    )

    invalid_citations: list[str] = Field(
        default_factory=list
    )

    feedback: str

    claim_assessments: list[ClaimAssessment] = Field(
        default_factory=list
    )

    conflict_assessments: list[ConflictAssessment] = Field(
        default_factory=list
    )

    summary_grounded: bool = False

class ResearchQuery(BaseModel):

    query: str = Field(
        min_length=1,
        max_length=500,
        description="A targeted document search query"
    )

    purpose: str = Field(
        description="Information this query should retrieve"
    )


class ResearchPlan(BaseModel):

    objective: str

    queries: list[ResearchQuery] = Field(
        min_length=1,
        max_length=5
    )

