
from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langchain_core.documents import Document


class RouteDecision(BaseModel):
    route: Literal["kb", "direct", "web"] = Field(
        description=(
            "kb for all company, HR, employment and employee-specific questions; "
            "direct for greetings and casual chat; "
            "web only for clearly public, non-HR information requests"
        )
    )


class EvidenceGrade(BaseModel):
    grade: Literal["good", "weak"] = Field(
        description="Whether evidence is sufficient to answer"
    )


class AgentState(TypedDict):
    question: str
    current_query: str

    # Authenticated user's access context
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
