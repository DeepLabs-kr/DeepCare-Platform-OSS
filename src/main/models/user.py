from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel
from common.enum.user_role import UserRoleEnum
from common.enum.user_provider import UserProviderEnum

class UserBase(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None

class User(UserBase):
    id: Optional[int] = None             # User ID
    role: UserRoleEnum                     # User role (e.g., admin, user)
    address: Optional[str] = None        # User address
    provider: Optional[UserProviderEnum] = None       # Authentication provider (e.g., Google, Facebook)
    provider_id: Optional[str] = None    # Provider-specific user ID
    created_at: Optional[datetime] = None       # Creation timestamp
    updated_at: Optional[datetime] = None        # Storage timestamp
    last_login_at: Optional[datetime] = None  # Last login timestamp
    fcm_token: Optional[str] = None  # FCM 토큰
    class Config:
        from_attributes = True

class Caregiver(User):
    elders: Optional[List['Elder']] = None
    class Config:
        from_attributes = True

class Guardian(User):
    elders: Optional[List['Elder']] = None
    class Config:
        from_attributes = True

class Elder(User):
    caregivers: Optional[List[Caregiver]] = None
    guardians: Optional[List[Guardian]] = None
    class Config:
        from_attributes = True

class UserToken(BaseModel):
    user_id: Optional[int] = None             # User ID
    access_token: Optional[str] = None        # Active authentication token
    refresh_token: Optional[str] = None       # Refresh token for renewing access
    expired_at: Optional[datetime] = None          # Expiration time for the access token
    class Config:
        from_attributes = True