from pydantic import BaseModel, Field

from app.llm.factory import get_llm
from app.llm.prompts import HYPOTHESIS_PROMPT
from config import AgentType

from typing import Literal

class Hypothesis(BaseModel):
    id: str
    title: str
    description: str
    likelihood: Literal["High", "Medium", "Low"]
    evidence_needed: list[str] = Field(
        default_factory=list
    )

class HypothesisOutput(BaseModel):
    hypotheses: list[Hypothesis] = Field(
        default_factory=list
    )


llm = get_llm(AgentType.HYPOTHESIS).with_structured_output(HypothesisOutput)



def hypothesis_node(state):

    result = llm.invoke(
        f"""
        {HYPOTHESIS_PROMPT}

        Incident:
        {state.get("incident", "")}

        Resource:
        {state.get("resource", "")}

        Resource Name:
        {state.get("resource_name", "")}

        Problem:
        {state.get("problem", "")}

        Conversation:
        {state.get("conversation", [])}

        Investigation Memory:
        {state.get("investigation_memory", {})}

        IMPORTANT:
        Return valid JSON matching the HypothesisOutput schema.

        Every hypothesis MUST contain:
        - id: string
        - title: string
        - description: string
        - likelihood: string
        - evidence_needed: array of strings

        `evidence_needed` MUST be an array, even when there is
        only one evidence item.

        Correct:
        "evidence_needed": ["Check Logic App Run History"]

        Incorrect:
        "evidence_needed": "Check Logic App Run History"
        """
    )

    state["hypotheses"] = [
        hypothesis.model_dump()
        for hypothesis in result.hypotheses
    ]

    return state