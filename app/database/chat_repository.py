from sqlalchemy.orm import Session

from app.database.models import ChatMessage


class ChatRepository:

    @staticmethod
    def save_message(
        db: Session,
        session_id: str,
        role: str,
        message: str,
    ):

        chat = ChatMessage(
            session_id=session_id,
            role=role,
            message=message,
        )

        db.add(chat)
        db.commit()
        db.refresh(chat)

        return chat

    @staticmethod
    def get_chat_history(
        db: Session,
        session_id: str,
    ):

        return (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at)
            .all()
        )

    @staticmethod
    def delete_chat(
        db: Session,
        session_id: str,
    ):

        (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .delete()
        )

        db.commit()