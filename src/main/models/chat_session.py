from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from models.chat_message import ChatMessage

class ChatSessionBase(BaseModel):
    event_id: Optional[int] = Field(None, description="Event ID for the chat session")
    user_id: int = Field(..., description="User identifier")
    title: Optional[str] = Field(None, description="Chat session title")
    context: Optional[str] = Field(None, description="Additional context for the chat session")
    keywords: Optional[List[str]] = Field(None, description="Keyword for the chat session")
    chats: Optional[List[ChatMessage]] = Field(None, description="Chat messages for the chat session")

class ChatSessionCreate(ChatSessionBase):
    pass

class ChatSessionUpdate(BaseModel):
    title: Optional[str] = None
    context: Optional[str] = None

class ChatSession(ChatSessionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

