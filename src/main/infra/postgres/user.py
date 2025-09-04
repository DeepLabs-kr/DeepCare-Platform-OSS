from sqlalchemy import Column, Integer, String, Text, DateTime, Table, ForeignKey
from sqlalchemy.orm import relationship
from .base import Base

caregiver_elder = Table(
    "caregiver_elder", Base.metadata,
    Column("caregiver_id", Integer, ForeignKey("user.id")),
    Column("elder_id", Integer, ForeignKey("user.id"))
)

guardian_elder = Table(
    "guardian_elder", Base.metadata,
    Column("guardian_id", Integer, ForeignKey("user.id")),
    Column("elder_id", Integer, ForeignKey("user.id"))
)

class User(Base):
    __tablename__ = "user"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    password = Column(String(255), nullable=True)
    name = Column(Text)
    role = Column(Text)  # 'caregiver', 'guardian', 'elder'
    provider = Column(Text)
    provider_id = Column(Text)
    created_at = Column(DateTime)
    updated_at = Column(DateTime)
    last_login_at = Column(DateTime)
    fcm_token = Column(Text)  # FCM 토큰 추가

    caregiving_elders = relationship(
        "User",
        secondary=caregiver_elder,
        primaryjoin=id==caregiver_elder.c.caregiver_id,
        secondaryjoin=id==caregiver_elder.c.elder_id,
        backref="caregivers"
    )
    guarding_elders = relationship(
        "User",
        secondary=guardian_elder,
        primaryjoin=id==guardian_elder.c.guardian_id,
        secondaryjoin=id==guardian_elder.c.elder_id,
        backref="guardians"
    )

class UserToken(Base):
    __tablename__ = "user_token"
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("user.id"))
    access_token = Column(String(255))
    refresh_token = Column(String(255))
    expired_at = Column(DateTime)