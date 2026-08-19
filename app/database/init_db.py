from app.database.database import Base, engine

# Import all models so SQLAlchemy knows about them
from app.database.models import (
    ChatSession,
    ChatMessage,
    InvestigationMemory,
)


def init_db():
    Base.metadata.create_all(bind=engine)

    