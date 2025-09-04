from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

import enum

class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"

class ChatMessageBase(BaseModel):
    session_id: int = Field(..., description="Chat session ID")
    user_id: int = Field(..., description="User ID")
    idx: Optional[int] = Field(None, description="Message index")
    role: Optional[MessageRole] = Field(MessageRole.USER, description="Message role (user/assistant/system)")
    content: str = Field(..., description="Message content")
    emotion: Optional[str] = Field(None, description="Message emotion")
    end: Optional[bool] = Field(False, description="Message end")

class ChatMessageCreate(ChatMessageBase):
    pass

class ChatMessageUpdate(BaseModel):
    content: Optional[str] = None

class ChatMessage(ChatMessageBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

