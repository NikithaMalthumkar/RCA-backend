from typing import TypedDict


class RCAState(TypedDict, total=False):

    # Conversation
    session_id: str
    conversation: list
    latest_message: str

    # Readiness / Intake
    readiness_status: str
    follow_up_questions: list[str]
    assistant_message: str
    workflow_status: str

    # Persistent investigation context
    investigation_memory: dict

    # Incident
    incident: str
    resource: str | None
    resource_name: str | None
    resource_group: str | None
    subscription: str | None
    region: str | None
    problem: str | None
    incident_category: str | None

    # Investigation
    hypotheses: list
    evidence_requirements: list
    collected_evidence: list
    validated_hypotheses: list

    # Final RCA
    root_cause: dict | None
    recommendations: list
    report: str | None