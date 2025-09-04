from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel

import enum

class EventType(str, enum.Enum):
    SCHEDULE = "schedule" # 일정 알림
    TODO = "todo" # 할 일 알림
    SENSOR = "sensor" # 센서 알림
    EMERGENCY = "emergency" # 재난 문자 알림
    ROTATION = "rotation" # 정기 안부 알림

class EventEmergencyLevel(str, enum.Enum):
    NORMAL = "normal" # 일반
    WARNING = "warning" # 경고
    EMERGENCY = "emergency" # 심각

class EventBase(BaseModel):
    type: Optional[EventType] = None
    level: Optional[EventEmergencyLevel] = None
    title: Optional[str] = None
    content: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    loop: Optional[bool] = False
    loop_days: Optional[int] = None # 반복 일자(월요일: 0, 화요일: 1, ..., 일요일: 6)
    loop_time: Optional[datetime] = None # 반복 시간
    meta: Optional[dict] = None # 추가 정보(정기 안부 - 추가 질문 설정 정보)

class EventCreate(EventBase):
    """POST용 DTO (id, created_at 자동 생성)"""
    pass

    
class EventUpdate(EventBase):
    """PUT/PATCH용 DTO EventType이 일정, 할 일 일 경우만 업데이트 허용"""
    type: Optional[str] = None
    level: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    loop: Optional[bool] = None
    loop_day: Optional[List[int]] = None
    loop_time: Optional[datetime] = None
    meta: Optional[Any] = None
    
class EventOut(EventBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True
