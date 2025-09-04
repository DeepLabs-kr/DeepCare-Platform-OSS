from sqlalchemy import Column, Integer, String, DateTime, Boolean, Float

from .base import Base

class Device(Base):
    __tablename__ = "device"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(255))
    type = Column(String(255))
    version = Column(String(255))
    firmware = Column(String(255))
    is_active = Column(Boolean, default=False)
    token = Column(String(255), unique=True)
    status = Column(String(255))
    location = Column(String(255))
    latitude = Column(Float)
    longitude = Column(Float)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)