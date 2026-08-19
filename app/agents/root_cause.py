from typing import Literal

from pydantic import BaseModel, Field

from app.llm.factory import get_llm
from app.llm.prompts import ROOT_CAUSE_PROMPT
from config import AgentType


class RootCauseOutput(BaseModel):
    summary: str
    confidence: Literal["High", "Medium", "Low"]
    supporting_evidence: list[str] = Field(
        default_factory=list
    )


llm = get_llm(
    AgentType.ROOT_CAUSE
).with_structured_output(RootCauseOutput)


def root_cause_node(state):

    result = llm.invoke(
        f"""
        {ROOT_CAUSE_PROMPT}

        Resource:
        {state.get("resource", "")}

        Resource Name:
        {state.get("resource_name", "")}

        Problem:
        {state.get("problem", "")}

        Validated Hypotheses:
        {state.get("validated_hypotheses", [])}

        Collected Evidence:
        {state.get("collected_evidence", [])}
        """
    )

    state["root_cause"] = {
        "summary": result.summary,
        "confidence": result.confidence,
        "supporting_evidence": result.supporting_evidence,
    }

    return state