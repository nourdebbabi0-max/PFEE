from __future__ import annotations

import uuid
from typing import Any

from langgraph.graph import END, StateGraph

from app.agents.nodes import (
    decision_node,
    effective_risk_tier,
    explainability_node,
    message_generation_node,
    monitoring_node,
    profiling_node,
)
from app.agents.state import AgentState


def _route_after_decision(state: AgentState) -> str:
    if effective_risk_tier(state.get("ml_outputs", {})) == "low":
        return "monitor"
    return "message"


def build_agent_graph():
    g = StateGraph(AgentState)
    g.add_node("profiling", profiling_node)
    g.add_node("explainability", explainability_node)
    g.add_node("decision", decision_node)
    g.add_node("message", message_generation_node)
    g.add_node("monitor", monitoring_node)

    g.set_entry_point("profiling")
    g.add_edge("profiling", "explainability")
    g.add_edge("explainability", "decision")
    g.add_conditional_edges("decision", _route_after_decision, {"message": "message", "monitor": "monitor"})
    g.add_edge("message", "monitor")
    g.add_edge("monitor", END)
    return g.compile()


_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_agent_graph()
    return _graph


def run_agent_graph(
    msisdn: str,
    features: dict[str, float],
    ml_outputs: dict[str, Any],
) -> dict[str, Any]:
    run_id = str(uuid.uuid4())
    initial: AgentState = {
        "msisdn": msisdn,
        "features": features,
        "ml_outputs": ml_outputs,
        "run_id": run_id,
        "errors": [],
    }
    graph = get_graph()
    final = graph.invoke(initial)
    return {
        "run_id": run_id,
        "profile": final.get("profile", {}),
        "explanations": final.get("explanations", {}),
        "decision": final.get("decision", {}),
        "message": final.get("message"),
        "errors": list(final.get("errors") or []),
    }
