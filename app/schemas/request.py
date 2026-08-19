from pydantic import BaseModel


class IncidentRequest(BaseModel):

    incident: str


class ChatRequest(BaseModel):

    session_id: str
    message: str