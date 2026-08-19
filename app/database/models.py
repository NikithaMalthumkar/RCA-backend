from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.sql import func

from app.database.database import Base


class ChatMessage(Base):

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(String, index=True)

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

    status = Column(
        String,
        default="COLLECTING_INFORMATION"
    )

    resource_type = Column(String)

    resource_name = Column(String)

    resource_group = Column(String)

    subscription_id = Column(String)

    problem = Column(String)

    time_window = Column(String)

    last_question = Column(String)

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    from sqlalchemy import Column
from sqlalchemy import DateTime
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy.sql import func

from app.database.database import Base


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