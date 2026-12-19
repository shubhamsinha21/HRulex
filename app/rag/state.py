
from typing import Literal
from typing_extensions import TypedDict

from pydantic import BaseModel, Field
from langchain_core.documents import Document


class RouteDecision(BaseModel):
    """Classify the question into an appropriate response route."""

    route: Literal["kb", "direct", "web"] = Field(
        description="kb for private HR questions, web for public information, direct for casual chat."
    )


class EvidenceGrade(BaseModel):
    """Evaluate whether retrieved evidence can answer the question."""

    grade: Literal["good", "weak"] = Field(
        description="Whether the available evidence sufficiently answers the question."
    )


class AgentState(TypedDict):
    question: str
    original_question: str
    conversation_history: list[dict]

    current_query: str
    user_role: str
    user_department: str | None

    kb_docs: list[Document]
    web_results: str

    kb_grade: str
    web_grade: str

    answer: str
    source_used: str

    retry_count: int
    trace: list[str]
    citations: list[dict]
    rewritten_query: str
