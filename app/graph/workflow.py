from langgraph.graph import StateGraph
from langgraph.graph import END

from app.graph.state import RCAState

from app.agents.parser import parser_node
from app.agents.hypothesis import hypothesis_node
from app.agents.evidence import evidence_node
from app.agents.collector import collector_node
from app.agents.validator import validator_node
from app.agents.root_cause import root_cause_node
from app.agents.recommendation import recommendation_node
from app.agents.report import report_node


def readiness_router(state: RCAState):

    if state.get("readiness_status") == "WAITING":
        state["workflow_status"] = "WAITING_FOR_USER"
        return "wait"

    if state.get("readiness_status") == "READY":
        state["workflow_status"] = "RUNNING"
        return "ready"

    state["workflow_status"] = "WAITING_FOR_USER"
    return "wait"

builder = StateGraph(RCAState)


builder.add_node("parser", parser_node)
builder.add_node("hypothesis", hypothesis_node)
builder.add_node("evidence", evidence_node)
builder.add_node("collector", collector_node)
builder.add_node("validator", validator_node)
builder.add_node("root_cause", root_cause_node)
builder.add_node("recommendation", recommendation_node)
builder.add_node("report", report_node)


builder.set_entry_point("parser")


builder.add_conditional_edges(
    "parser",
    readiness_router,
    {
        "wait": END,
        "ready": "hypothesis",
    },
)


builder.add_edge(
    "hypothesis",
    "evidence",
)

builder.add_edge(
    "evidence",
    "collector",
)

builder.add_edge(
    "collector",
    "validator",
)

builder.add_edge(
    "validator",
    "root_cause",
)

builder.add_edge(
    "root_cause",
    "recommendation",
)

builder.add_edge(
    "recommendation",
    "report",
)

builder.add_edge(
    "report",
    END,
)


graph = builder.compile()