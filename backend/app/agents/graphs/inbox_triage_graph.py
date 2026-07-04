from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.inbox_triage_agent import InboxTriageAgent


class InboxTriageState(TypedDict):
    db: Any
    user: Any
    llm: Any
    thread: Any
    result: Any
    review_flagged: bool


def _triage_node(state: InboxTriageState) -> dict:
    agent = InboxTriageAgent(state["db"], state["user"], state["llm"])
    result = agent.run(state["thread"], workflow="inbox_triage")
    return {"result": result}


def _route_after_triage(state: InboxTriageState) -> str:
    return "flag_for_review" if state["result"].needs_human_review else "auto_file"


def _flag_for_review_node(state: InboxTriageState) -> dict:
    return {"review_flagged": True}


def _auto_file_node(state: InboxTriageState) -> dict:
    return {"review_flagged": False}


def build_inbox_triage_graph():
    """detect -> classify, then branch: flag high-uncertainty threads for human
    review vs auto-file low-risk ones. The branch itself is a no-op today but
    establishes where an auto-notify/auto-archive tool call would plug in."""
    graph = StateGraph(InboxTriageState)
    graph.add_node("triage", _triage_node)
    graph.add_node("flag_for_review", _flag_for_review_node)
    graph.add_node("auto_file", _auto_file_node)

    graph.set_entry_point("triage")
    graph.add_conditional_edges(
        "triage",
        _route_after_triage,
        {"flag_for_review": "flag_for_review", "auto_file": "auto_file"},
    )
    graph.add_edge("flag_for_review", END)
    graph.add_edge("auto_file", END)
    return graph.compile()
