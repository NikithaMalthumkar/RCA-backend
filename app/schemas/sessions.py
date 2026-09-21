from typing import Any

from pydantic import BaseModel


class SessionResponse(BaseModel):
    session_id: str
    title: str
    status: str


class SessionHistoryResponse(BaseModel):
    session_id: str
    title: str
    status: str
    messages: list[dict[str, str]]
    analysis: dict[str, Any] | None = None


class DeleteSessionResponse(BaseModel):
    session_id: str
    status: str