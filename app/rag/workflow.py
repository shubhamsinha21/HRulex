import logging
from typing import Literal
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch
from langgraph.graph import StateGraph, START, END
from app.core.config import get_settings
from app.rag.state import AgentState, RouteDecision, EvidenceGrade
from app.rag.vectorstore import get_retriever

logger = logging.getLogger(__name__)
settings = get_settings()


_llm = None
_web_search = None


def llm():
    """Initialize and cache the Groq chat model."""
    global _llm

    if _llm is None:
        if not settings.groq_api_key:
            raise RuntimeError("GROQ_API_KEY is missing")

        _llm = ChatGroq(
            model=settings.groq_model,
            temperature=0,
            api_key=settings.groq_api_key,
        )

    return _llm



def web_search_tool():
    """Initialize and cache the Tavily web search tool."""
    global _web_search

    if _web_search is None:
        if not settings.tavily_api_key:
            raise RuntimeError("TAVILY_API_KEY is missing")

        _web_search = TavilySearch(
            tavily_api_key=settings.tavily_api_key,
            max_results=5,
            topic="general",
            include_answer=True,
            include_raw_content=False,
        )

    return _web_search


def add_trace(state: AgentState, message: str):
    """Append a message to the agent execution trace."""
    return [*state.get("trace", []), message]



def route_question(state: AgentState):
    """Route HR questions privately and public questions to web search."""
    router = llm().with_structured_output(
        RouteDecision,
        method="json_mode",
    )

    decision = router.invoke(f"""
You route messages for an enterprise HR policy and employee support assistant.

Use kb for ALL questions involving:
- Company HR policies, leave, holidays, benefits and payroll.
- Attendance, remote work, onboarding and performance.
- Expenses, travel, workplace conduct and employee support.
- Personal employment situations or company-specific information.
- Any ambiguous question that could involve confidential HR information.

Use web ONLY for clearly public, non-HR information requests
that do not involve the user's employer, employment or personal information.

Use direct only for greetings, thanks and casual conversation.

PRIVACY RULE:
Never classify an HR, employment or employee-specific question as web.
When uncertain, choose kb.

Question: {state['question']}

Return valid JSON:
{{"route":"kb"}}, {{"route":"direct"}} or {{"route":"web"}}.
""")

    return {
        "source_used": decision.route,
        "trace": add_trace(
            state,
            f"Router → {decision.route.upper()}",
        ),
    }


def route_after_router(
    state: AgentState,
) -> Literal["retrieve_kb", "direct_answer", "search_web"]:
    """Select the private KB, direct response or public web route."""
    if state["source_used"] == "web":
        return "search_web"

    if state["source_used"] == "direct":
        return "direct_answer"

    return "retrieve_kb"



def route_after_router(state: AgentState) -> Literal["retrieve_kb", "direct_answer"]:
    """Choose between knowledge retrieval and a direct response."""
    return "retrieve_kb" if state["source_used"] == "kb" else "direct_answer"


def retrieve_kb(state: AgentState):
    """Retrieve HR documents allowed for the authenticated user."""
    docs = get_retriever(
        user_role=state["user_role"],
        user_department=state.get("user_department"),
    ).invoke(state["current_query"])

    return {
        "kb_docs": docs,
        "trace": add_trace(
            state,
            f"Permission-aware KB retrieval → {len(docs)} chunks",
        ),
    }


def grade_kb(state: AgentState):
    """Evaluate whether retrieved HR documents provide sufficient evidence."""
    grader = llm().with_structured_output(
        EvidenceGrade,
        method="json_mode",
    )

    context = "\n\n".join(
        f"Source: {d.metadata.get('source', 'unknown')}\n{d.page_content}"
        for d in state["kb_docs"]
    )

    grade = grader.invoke(f"""
You grade evidence for an enterprise HR policy and employee support assistant.

Question: {state['question']}

Private company HR KB evidence:
{context}

Return good only if the evidence is sufficient to answer confidently and specifically.
Otherwise return weak.

JSON: {{"grade":"good"}} or {{"grade":"weak"}}.
""")

    return {
        "kb_grade": grade.grade,
        "trace": add_trace(
            state,
            f"KB evidence grade → {grade.grade.upper()}",
        ),
    }



def after_kb(
    state: AgentState,
) -> Literal["generate_from_kb", "insufficient"]:
    """Keep HR questions private when internal evidence is insufficient."""
    return (
        "generate_from_kb"
        if state["kb_grade"] == "good"
        else "insufficient"
    )



def search_web(state: AgentState):
    """Search the public web when private HR evidence is insufficient."""
    result = web_search_tool().invoke({
        "query": state["current_query"]
    })

    lines = []
    citations = []

    if isinstance(result, dict):
        if result.get("answer"):
            lines.append("Search answer: " + result["answer"])

        for item in result.get("results", []):
            title = item.get("title", "")
            url = item.get("url", "")
            content = item.get("content", "")

            lines.append(
                f"Title: {title}\nURL: {url}\nContent: {content}"
            )

            citations.append({
                "title": title or url,
                "url": url,
                "type": "web",
            })
    else:
        lines.append(str(result))

    return {
        "web_results": "\n\n".join(lines),
        "citations": citations,
        "source_used": "web",
        "trace": add_trace(
            state,
            "Web fallback → Tavily search",
        ),
    }


def grade_web(state: AgentState):
    """Evaluate whether public web results provide sufficient evidence."""
    grader = llm().with_structured_output(
        EvidenceGrade,
        method="json_mode",
    )

    grade = grader.invoke(f"""
Question: {state['question']}

Web evidence:
{state['web_results']}

Return good if the evidence is sufficient and directly relevant.
Otherwise return weak.

Return valid JSON like {{"grade":"good"}} or {{"grade":"weak"}}.
""")

    return {
        "web_grade": grade.grade,
        "trace": add_trace(
            state,
            f"Web evidence grade → {grade.grade.upper()}",
        ),
    }


def after_web(state: AgentState) -> Literal[
    "generate_from_web",
    "rewrite_query",
    "insufficient",
]:
    """Choose the next step based on web evidence quality and retry limit."""
    if state["web_grade"] == "good":
        return "generate_from_web"

    if state["retry_count"] < settings.max_retries:
        return "rewrite_query"

    return "insufficient"



def rewrite_query(state: AgentState):
    """Rewrite a public query without introducing private HR information."""
    rewritten = llm().invoke(f"""
Rewrite this public information search query for better web retrieval.

Preserve its original public-information intent.
Do not introduce company, employee, employment or personal information.
Do not answer. Return only the rewritten query.

Question: {state['question']}
""").content.strip()

    return {
        "current_query": rewritten,
        "retry_count": state["retry_count"] + 1,
        "trace": add_trace(
            state,
            f"Public query rewrite → {rewritten}",
        ),
    }



def generate_from_kb(state: AgentState):
    """Generate an HR answer using only private knowledge base evidence."""
    context = "\n\n".join(
        f"[Source: {d.metadata.get('source', 'unknown')}]\n{d.page_content}"
        for d in state["kb_docs"]
    )

    answer = llm().invoke(f"""
You are an enterprise HR policy and employee support copilot.

Answer ONLY from the private company HR KB below.
Be concise, practical, respectful, and policy-grounded.
If steps are present, present them clearly.
Do not invent policy details.
Mention that the answer is based on the company's private knowledge base.

Question: {state['question']}

Private KB:
{context}
""").content

    citations = []
    seen = set()

    for d in state["kb_docs"]:
        src = d.metadata.get("source", "Private KB")

        if src not in seen:
            seen.add(src)
            citations.append({
                "title": src.split("/")[-1],
                "url": "",
                "type": "private_kb",
            })

    return {
        "answer": answer,
        "source_used": "private_kb",
        "citations": citations,
        "trace": add_trace(
            state,
            "Answer generation → PRIVATE KB",
        ),
    }


def generate_from_web(state: AgentState):
    """Generate an answer using external public web evidence."""
    answer = llm().invoke(f"""
You are an enterprise HR policy and employee support copilot.

The private company HR KB was insufficient.

Answer ONLY from the web evidence below.
Clearly say this is external public information and may require HR validation before being treated as company policy or employment guidance.

Question: {state['question']}

Web evidence:
{state['web_results']}
""").content

    return {
        "answer": answer,
        "source_used": "web_search",
        "trace": add_trace(
            state,
            "Answer generation → WEB SEARCH",
        ),
    }


def direct_answer(state: AgentState):
    """Respond directly to casual messages without knowledge retrieval."""
    answer = llm().invoke(
        f"Respond briefly and naturally to: {state['question']}"
    ).content

    return {
        "answer": answer,
        "source_used": "direct",
        "trace": add_trace(
            state,
            "Direct response → no retrieval",
        ),
    }


def insufficient(state: AgentState):
    """Return a safe fallback when reliable evidence is unavailable."""
    return {
        "answer": (
            "I couldn't find enough reliable evidence in the company HR "
            "knowledge base or external search to answer confidently. "
            "Please contact the HR team or provide more details."
        ),
        "source_used": "insufficient_evidence",
        "trace": add_trace(
            state,
            "Stopped → insufficient reliable evidence",
        ),
    }

# build graph


def build_graph():
    """Build and compile the HR assistant's LangGraph workflow."""
    graph = StateGraph(AgentState)

    for name, fn in {
        "route_question": route_question,
        "retrieve_kb": retrieve_kb,
        "grade_kb": grade_kb,
        "search_web": search_web,
        "grade_web": grade_web,
        "rewrite_query": rewrite_query,
        "generate_from_kb": generate_from_kb,
        "generate_from_web": generate_from_web,
        "direct_answer": direct_answer,
        "insufficient": insufficient,
    }.items():
        graph.add_node(name, fn)

    graph.add_edge(START, "route_question")

    graph.add_conditional_edges(
        "route_question",
        route_after_router,
        {
            "retrieve_kb": "retrieve_kb",
            "direct_answer": "direct_answer",
            "search_web": "search_web"
        },
    )

    graph.add_edge("retrieve_kb", "grade_kb")

    graph.add_conditional_edges(
    "grade_kb",
    after_kb,
    {
        "generate_from_kb": "generate_from_kb",
        "insufficient": "insufficient",
    },
)

    graph.add_edge("search_web", "grade_web")

    graph.add_conditional_edges(
        "grade_web",
        after_web,
        {
            "generate_from_web": "generate_from_web",
            "rewrite_query": "rewrite_query",
            "insufficient": "insufficient",
        },
    )

    graph.add_edge("rewrite_query", "search_web")

    graph.add_edge("generate_from_kb", END)
    graph.add_edge("generate_from_web", END)
    graph.add_edge("direct_answer", END)
    graph.add_edge("insufficient", END)

    return graph.compile()


agent_graph = build_graph()


def ask(
    question: str,
    user_role: str,
    user_department: str | None = None,
):
    """Run the HR assistant workflow with the user's access context."""
    initial: AgentState = {
        "question": question,
        "current_query": question,
        "user_role": user_role,
        "user_department": user_department,
        "kb_docs": [],
        "web_results": "",
        "kb_grade": "",
        "web_grade": "",
        "answer": "",
        "source_used": "",
        "retry_count": 0,
        "trace": [],
        "citations": [],
    }

    return agent_graph.invoke(initial)