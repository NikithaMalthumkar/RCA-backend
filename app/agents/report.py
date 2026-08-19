from pydantic import BaseModel

from app.llm.factory import get_llm
from app.llm.prompts import REPORT_PROMPT
from config import AgentType


class ReportOutput(BaseModel):
    report: str


llm = get_llm(
    AgentType.REPORT
).with_structured_output(ReportOutput)


def report_node(state):

    result = llm.invoke(
        f"""
        {REPORT_PROMPT}

        Resource:
        {state.get("resource", "")}

        Resource Name:
        {state.get("resource_name", "")}

        Problem:
        {state.get("problem", "")}

        Root Cause:
        {state.get("root_cause", "")}

        Confidence:
        {state.get("root_cause_confidence", "")}

        Supporting Evidence:
        {state.get("supporting_evidence", [])}

        Recommendations:
        {state.get("recommendations", [])}
        """
    )

    state["report"] = result.report
    state["workflow_status"] = "COMPLETED"

    return state