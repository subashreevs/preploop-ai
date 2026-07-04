from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.context_retrieval_agent import ContextRetrievalAgent
from app.agents.interview_prep_agent import InterviewPrepAgent
from app.agents.meeting_detection_agent import MeetingDetectionAgent
from app.agents.meeting_prep_agent import MeetingPrepAgent

INTERVIEW_TYPES = {"interview", "recruiter_call", "technical_interview"}


class MeetingPrepState(TypedDict):
    db: Any
    user: Any
    llm: Any
    event: Any
    meeting_type_result: Any
    sources_text: str
    source_ids: list[str]
    brief: Any


def _detect_type_node(state: MeetingPrepState) -> dict:
    agent = MeetingDetectionAgent(state["db"], state["user"], state["llm"])
    result = agent.run(state["event"], workflow="meeting_prep")
    return {"meeting_type_result": result}


def _retrieve_context_node(state: MeetingPrepState) -> dict:
    agent = ContextRetrievalAgent(state["db"], state["user"], state["llm"])
    retrieved = agent.run(state["event"], workflow="meeting_prep")
    return {"sources_text": retrieved["sources_text"], "source_ids": retrieved["source_ids"]}


def _interview_prep_node(state: MeetingPrepState) -> dict:
    agent = InterviewPrepAgent(state["db"], state["user"], state["llm"])
    brief = agent.run(
        state["event"],
        state["sources_text"],
        state["source_ids"],
        company_or_org=state["meeting_type_result"].company_or_org,
        workflow="meeting_prep",
    )
    return {"brief": brief}


def _general_prep_node(state: MeetingPrepState) -> dict:
    agent = MeetingPrepAgent(state["db"], state["user"], state["llm"])
    brief = agent.run(
        state["event"], state["sources_text"], state["source_ids"], workflow="meeting_prep"
    )
    return {"brief": brief}


def _route_by_type(state: MeetingPrepState) -> str:
    event_type = state["meeting_type_result"].event_type.value
    return "interview_prep" if event_type in INTERVIEW_TYPES else "general_prep"


def build_meeting_prep_graph():
    """detect_type -> retrieve_context -> (interview_prep | general_prep)."""
    graph = StateGraph(MeetingPrepState)
    graph.add_node("detect_type", _detect_type_node)
    graph.add_node("retrieve_context", _retrieve_context_node)
    graph.add_node("interview_prep", _interview_prep_node)
    graph.add_node("general_prep", _general_prep_node)

    graph.set_entry_point("detect_type")
    graph.add_edge("detect_type", "retrieve_context")
    graph.add_conditional_edges(
        "retrieve_context",
        _route_by_type,
        {"interview_prep": "interview_prep", "general_prep": "general_prep"},
    )
    graph.add_edge("interview_prep", END)
    graph.add_edge("general_prep", END)
    return graph.compile()
