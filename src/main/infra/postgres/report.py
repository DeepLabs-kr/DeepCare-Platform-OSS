from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from .base import Base

class Report(Base):
    __tablename__ = "report"

    session_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer)
    device_id = Column(Integer)
    type = Column(Text)
    date = Column(Integer)
    duration = Column(Integer)
    selection = Column(Text)
    device_data = Column(Text)
    device_summary = Column(Text)
    disease_summary = Column(Text)
    summary = Column(Text)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)