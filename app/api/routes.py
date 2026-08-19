from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.database import get_db

from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
)

from app.services.conversation_service import (
    ConversationService,
)


router = APIRouter()


@router.post(
    "/chat",
    response_model=ChatResponse,
)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
):

    return ConversationService.chat(
        db=db,
        session_id=request.session_id,
        message=request.message,
    )