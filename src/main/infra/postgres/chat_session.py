from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from .base import Base

# SQLAlchemy Model
class ChatSessionModel(Base):
    __tablename__ = "chat_session"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    event_id = Column(Integer)
    title = Column(String(200))
    context = Column(Text)
    keywords = Column(Text)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
