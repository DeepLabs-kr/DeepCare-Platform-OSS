from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

class UserSession(Base):
    __tablename__ = "user_session"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"))
    access_token = Column(String(255), unique=True)
    user_agent = Column(String(255))
    ip_address = Column(String(50))
    created_at = Column(DateTime)
    expired_at = Column(DateTime)
    is_active = Column(Integer, default=1)  # 1: active, 0: logged out

    user = relationship("User") 