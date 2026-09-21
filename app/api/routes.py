
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.responses import StreamingResponse
from app.database.database import get_db

from app.database.session_repository import SessionRepository
from app.database.chat_repository import ChatRepository
from app.database.investigation_repository import InvestigationRepository

from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.sessions import (
    SessionResponse,
    SessionHistoryResponse,
    DeleteSessionResponse,
)

from app.services.conversation_service import ConversationService

from app.schemas.chat import (
    ChatRequest,
    ChatResponse,
)

from app.services.conversation_service import (
    ConversationService,
)


router = APIRouter()

@router.post("/chat/stream")
def chat_stream(
    request: ChatRequest,
    db: Session = Depends(get_db),
):

    return StreamingResponse(
        ConversationService.stream_chat(
            db=db,
            session_id=request.session_id,
            message=request.message,
        ),
        media_type="text/event-stream",
    )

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

@router.get(
    "/sessions",
    response_model=list[SessionResponse],
)
def get_sessions(
    db: Session = Depends(get_db),
):

    sessions = SessionRepository.get_all_sessions(db)

    return [
        {
            "session_id": session.session_id,
            "title": session.title,
            "status": session.status,
        }
        for session in sessions
    ]
@router.get(
    "/sessions/{session_id}",
    response_model=SessionHistoryResponse,
)
def get_session(
    session_id: str,
    db: Session = Depends(get_db),
):

    session = SessionRepository.get_session(
        db,
        session_id,
    )

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    messages = ChatRepository.get_chat_history(
        db,
        session_id,
    )

    memory = InvestigationRepository.get_memory(
        db,
        session_id,
    )

    analysis = None

    if memory:
        analysis = {
            "root_cause": memory.root_cause or {},
            "recommendations": memory.recommendations or [],
            "report": memory.report or "",
        }

    return {
        "session_id": session.session_id,
        "title": session.title,
        "status": session.status,
        "messages": [
            {
                "role": message.role,
                "message": message.message,
            }
            for message in messages
        ],
        "analysis": analysis,
    }

@router.delete(
    "/sessions/{session_id}",
    response_model=DeleteSessionResponse,
)
def delete_session(
    session_id: str,
    db: Session = Depends(get_db),
):

    session = SessionRepository.get_session(
        db,
        session_id,
    )

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Session not found",
        )

    ChatRepository.delete_chat(
        db,
        session_id,
    )

    InvestigationRepository.delete_memory(
        db,
        session_id,
    )

    SessionRepository.delete_session(
        db,
        session_id,
    )

    return {
        "session_id": session_id,
        "status": "DELETED",
    }