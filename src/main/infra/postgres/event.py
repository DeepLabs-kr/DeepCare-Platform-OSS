from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.orm import relationship
from .base import Base

class Event(Base):
    __tablename__ = "event"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type = Column(Text)
    level = Column(Text)
    title = Column(Text)
    content = Column(Text)
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    loop = Column(Boolean)
    loop_days = Column(Integer)
    loop_time = Column(DateTime)
    meta = Column(Text)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)