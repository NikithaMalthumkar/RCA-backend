from pydantic import BaseModel, Field

from app.llm.factory import get_llm
from app.llm.prompts import RECOMMENDATION_PROMPT
from config import AgentType


class RecommendationOutput(BaseModel):
    recommendations: list[str] = Field(
        default_factory=list
    )


llm = get_llm(
    AgentType.RECOMMENDATION
).with_structured_output(RecommendationOutput)


def recommendation_node(state):

    result = llm.invoke(
        f"""
        {RECOMMENDATION_PROMPT}

        Resource:
        {state.get("resource", "")}

        Resource Name:
        {state.get("resource_name", "")}

        Problem:
        {state.get("problem", "")}

        Root Cause:
        {state.get("root_cause", {})}

        Confidence:
        {state.get("root_cause_confidence", "")}

        Supporting Evidence:
        {state.get("supporting_evidence", [])}
        """
    )

    state["recommendations"] = [
        recommendation
        for recommendation in result.recommendations
    ]

    return state