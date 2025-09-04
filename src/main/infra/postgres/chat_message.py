from sqlalchemy import Column, Integer, Text, DateTime, Boolean
from datetime import datetime
from .base import Base

class ChatMessageModel(Base):
    __tablename__ = "chat_message"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer)
    idx = Column(Integer)
    role = Column(Text)
    content = Column(Text)
    emotion = Column(Text)
    end = Column(Boolean)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    