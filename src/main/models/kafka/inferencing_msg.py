from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel
from common.enum.inferencing_type import InferencingTypeEnum

class InferencingMsgBase(BaseModel):
    pass

class InferencingMsg(InferencingMsgBase):
    device_id: str
    event_type: Optional[InferencingTypeEnum] = None
    event_time: Optional[datetime] = None
    
    def mapping_entity(self, device_id: str, event_type: InferencingTypeEnum, event_time: datetime) -> 'InferencingMsg':
        return InferencingMsg(
            device_id=device_id,
            event_type=event_type,
            event_time=event_time
        )
    
    def mapping_entity_from_dict(self, data: dict) -> 'InferencingMsg':
        return InferencingMsg(
            device_id=str(data.get('device_id') if data.get('device_id') else ''),
            event_type=InferencingTypeEnum(data.get('event_type')) if data.get('event_type') else None,
            event_time=datetime.fromisoformat(data['event_time']) if data.get('event_time') else None
        )
    
    def to_dict(self) -> dict:
        return {
            "device_id": self.device_id,
            "event_type": self.event_type.value if self.event_type else None,
            "event_time": self.event_time.isoformat() if self.event_time else None
        }