from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel
from models.chat_session import ChatSession
from models.chat_message import ChatMessage
from models.device import Device
# from models.chat_report_selection import ChatReportSelection

class ChatReportBase(BaseModel):
    pass

class ChatReport(ChatReportBase):
    session_id: Optional[int] = None
    session: Optional[ChatSession] = None
    user_id: Optional[int] = None
    type: Optional[str] = None
    date: Optional[int] = None
    duration: Optional[int] = None
    selection: Optional[List[dict]] = None
    device: Optional[Device] = None
    device_data: Optional[dict] = None
    device_summary: Optional[str] = None
    disease_summary: Optional[dict] = None
    chats: Optional[List[ChatMessage]] = None
    summary: Optional[str] = None
    
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    class Config:
        from_attributes = True