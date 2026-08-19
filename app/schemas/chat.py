from typing import Any

from pydantic import BaseModel


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    session_id: str
    status: str
    assistant_message: str
    analysis: dict[str, Any] | None = None