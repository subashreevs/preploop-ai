from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.agents.followup_agent import FollowUpAgent


class FollowupState(TypedDict):
    db: Any
    user: Any
    llm: Any
    followup: Any
    draft_action: Any


def _check_state_node(state: FollowupState) -> dict:
    agent = FollowUpAgent(state["db"], state["user"], state["llm"])
    followup = agent.refresh_state(state["followup"], workflow="followup_check")
    return {"followup": followup}


def _propose_draft_node(state: FollowupState) -> dict:
    agent = FollowUpAgent(state["db"], state["user"], state["llm"])
    action = agent.propose_followup_draft(state["followup"], workflow="followup_check")
    return {"draft_action": action}


def _route(state: FollowupState) -> str:
    return "propose_draft" if state["followup"].state.value == "followup_due" else "end"


def build_followup_graph():
    """check_state -> branch: if now due, propose a follow-up draft (still
    gated behind approval); otherwise end without generating anything."""
    graph = StateGraph(FollowupState)
    graph.add_node("check_state", _check_state_node)
    graph.add_node("propose_draft", _propose_draft_node)

    graph.set_entry_point("check_state")
    graph.add_conditional_edges(
        "check_state", _route, {"propose_draft": "propose_draft", "end": END}
    )
    graph.add_edge("propose_draft", END)
    return graph.compile()
