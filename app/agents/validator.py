from typing import Literal

from pydantic import BaseModel, Field

from app.llm.factory import get_llm
from app.llm.prompts import VALIDATOR_PROMPT
from config import AgentType


class ValidatedHypothesis(BaseModel):
    hypothesis_id: str
    confidence: Literal["High", "Medium", "Low"]
    status: Literal[
        "SUPPORTED",
        "PARTIALLY_SUPPORTED",
        "REJECTED"
    ]
    reason: str
    supporting_evidence: list[str] = Field(
        default_factory=list
    )


class ValidatorOutput(BaseModel):
    validated_hypotheses: list[ValidatedHypothesis] = Field(
        default_factory=list
    )


llm = get_llm(
    AgentType.VALIDATOR
).with_structured_output(ValidatorOutput)


def validator_node(state):

    result = llm.invoke(
        f"""
        {VALIDATOR_PROMPT}

        Resource:
        {state.get("resource", "")}

        Resource Name:
        {state.get("resource_name", "")}

        Problem:
        {state.get("problem", "")}

        Hypotheses:
        {state.get("hypotheses", [])}

        Collected Evidence:
        {state.get("collected_evidence", [])}
        """
    )

    state["validated_hypotheses"] = [
        hypothesis.model_dump()
        for hypothesis in result.validated_hypotheses
    ]

    return state