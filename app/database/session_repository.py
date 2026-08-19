from sqlalchemy.orm import Session

from app.database.models import ChatSession


class SessionRepository:

    @staticmethod
    def create_session(
        db: Session,
        session_id: str,
    ):

        session = ChatSession(
            session_id=session_id
        )

        db.add(session)
        db.commit()
        db.refresh(session)

        return session

    @staticmethod
    def get_session(
        db: Session,
        session_id: str,
    ):

        return (
            db.query(ChatSession)
            .filter(
                ChatSession.session_id == session_id
            )
            .first()
        )

    @staticmethod
    def update_title(
        db: Session,
        session: ChatSession,
        title: str,
    ):

        session.title = title

        db.commit()
        db.refresh(session)

        return session

    @staticmethod
    def update_status(
        db: Session,
        session: ChatSession,
        status: str,
    ):

        session.status = status

        db.commit()
        db.refresh(session)

        return session

    @staticmethod
    def delete_session(
        db: Session,
        session_id: str,
    ):

        (
            db.query(ChatSession)
            .filter(
                ChatSession.session_id == session_id
            )
            .delete()
        )

        db.commit()

    @staticmethod
    def get_all_sessions(
        db: Session,
    ):

        return (
            db.query(ChatSession)
            .order_by(ChatSession.updated_at.desc())
            .all()
        )

        

