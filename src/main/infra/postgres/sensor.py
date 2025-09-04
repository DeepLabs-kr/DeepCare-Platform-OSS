from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.orm import relationship
from .base import Base

class Sensor(Base):
    __tablename__ = "sensor"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(Text)
    description = Column(Text)
    model = Column(Text)
    type = Column(Text, index=True)
    dependency_type = Column(Text)
    dependency_id = Column(Integer)
    data_name = Column(Text)
    data_unit = Column(Text)
    status = Column(Text)
    protocol = Column(Text)
    
    created_at = Column(DateTime, nullable=False)
    stored_at = Column(DateTime)
