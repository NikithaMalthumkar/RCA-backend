from pydantic import BaseModel

from app.llm.factory import get_llm
from app.llm.prompts import EVIDENCE_PROMPT
from config import AgentType


class EvidenceItem(BaseModel):
    hypothesis_id: str
    required_evidence: list[str]


class EvidenceOutput(BaseModel):
    evidence: list[EvidenceItem]


llm = get_llm(AgentType.EVIDENCE).with_structured_output(EvidenceOutput)

def evidence_node(state):

    result = llm.invoke(
        f"""
        {EVIDENCE_PROMPT}

        Return the response as JSON matching the required schema.
        Do not add fields outside the schema.

        Resource:
        {state.get("resource", "")}

        Resource name:
        {state.get("resource_name", "")}

        Problem:
        {state.get("problem", "")}

        Hypotheses:
        {state.get("hypotheses", [])}
        """
    )

    state["evidence_requirements"] = [
    {
        "hypothesis_id": item.hypothesis_id,
        "required_evidence": item.required_evidence,
    }
    for item in result.evidence
]