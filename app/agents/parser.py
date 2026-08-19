from pydantic import BaseModel, Field
from typing import Literal
from app.llm.factory import get_llm
from app.llm.prompts import PARSER_PROMPT
from config import AgentType


class ParsedIncident(BaseModel):
    resource: str | None = None
    problem: str | None = None

    resource_name: str | None = None
    subscription: str | None = None
    resource_group: str | None = None
    region: str | None = None

    incident_category: str | None = None

    readiness_status: Literal["READY", "WAITING"]

    missing_information: list[str] = Field(
        default_factory=list
    )

    assistant_message: str = ""

llm = get_llm(
    AgentType.PARSER
).with_structured_output(ParsedIncident)


def parser_node(state):

    result = llm.invoke(
        f"""
        {PARSER_PROMPT}

        Latest user message:
        {state.get("latest_message", "")}

        Existing incident:
        {state.get("incident", "")}

        Existing investigation memory:
        {state.get("investigation_memory", {})}
        """
    )


    print("========== PARSER RESULT ==========")
    print(result)
    print("===================================")

    state["resource"] = result.resource
    state["problem"] = result.problem

    state["resource_name"] = result.resource_name
    state["subscription"] = result.subscription
    state["resource_group"] = result.resource_group
    state["region"] = result.region

    state["incident_category"] = result.incident_category

    state["assistant_message"] = result.assistant_message

    state["readiness_status"] = result.readiness_status

    if result.readiness_status == "WAITING":

        state["workflow_status"] = "WAITING_FOR_USER"

        state["follow_up_questions"] = (
            result.missing_information
        )

        return state

    state["workflow_status"] = "RUNNING"
    state["follow_up_questions"] = []

    return state