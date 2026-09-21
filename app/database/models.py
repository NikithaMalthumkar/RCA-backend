from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import JSON
from sqlalchemy.sql import func

from app.database.database import Base


class ChatMessage(Base):

    __tablename__ = "chat_messages"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    session_id = Column(
        String,
        index=True
    )

    role = Column(String)

    message = Column(String)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class InvestigationMemory(Base):

    __tablename__ = "investigation_memory"

    session_id = Column(
        String,
        primary_key=True
    )

    # -------------------------
    # Investigation status
    # -------------------------

    status = Column(
        String,
        default="COLLECTING_INFORMATION"
    )

    # -------------------------
    # Incident information
    # -------------------------

    resource_type = Column(String)

    resource_name = Column(String)

    resource_group = Column(String)

    subscription_id = Column(String)

    region = Column(String)

    problem = Column(String)

    incident_category = Column(String)

    time_window = Column(String)

    last_question = Column(String)

    # -------------------------
    # RCA state
    # -------------------------

    hypotheses = Column(
        JSON,
        default=list
    )

    evidence_requirements = Column(
        JSON,
        default=list
    )

    logs = Column(
        JSON,
        default=list
    )

    validated_hypotheses = Column(
        JSON,
        default=list
    )

    root_cause = Column(
        JSON,
        default=dict
    )

    recommendations = Column(
        JSON,
        default=list
    )

    report = Column(String)

    # -------------------------
    # Timestamp
    # -------------------------

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )


class ChatSession(Base):

    __tablename__ = "chat_sessions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    session_id = Column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    title = Column(
        String,
        default="New Investigation"
    )

    status = Column(
        String,
        default="ACTIVE"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )