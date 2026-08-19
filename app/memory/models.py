from pydantic import BaseModel


class InvestigationMemory(BaseModel):

    session_id: str

    status: str = "COLLECTING_INFORMATION"

    resource_type: str | None = None

    resource_name: str | None = None

    resource_group: str | None = None

    subscription_id: str | None = None

    problem: str | None = None

    time_window: str | None = None

    incident_description: str | None = None

    last_question: str | None = None