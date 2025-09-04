from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel
from common.enum.command_type import CommandTypeEnum

class CommandMsgBase(BaseModel):
    pass

class CommandMsg(CommandMsgBase):
    device_id: str
    cmd_type: Optional[CommandTypeEnum] = None
    event_time: Optional[datetime] = None
    
    def mapping_entity(self, device_id: str, cmd_type: CommandTypeEnum, event_time: datetime) -> 'CommandMsg':
        return CommandMsg(
            device_id=device_id,
            cmd_type=cmd_type,
            event_time=event_time
        )
    
    def mapping_entity_from_dict(self, data: dict) -> 'CommandMsg':
        return CommandMsg(
            device_id=str(data.get('device_id') if data.get('device_id') else ''),
            cmd_type=CommandTypeEnum(data.get('cmd_type')) if data.get('cmd_type') else None,
            event_time=datetime.fromisoformat(data['event_time']) if data.get('event_time') else None
        )
    
    def to_dict(self) -> dict:
        return {
            "device_id": self.device_id,
            "event_type": self.cmd_type.value if self.cmd_type else None,
            "event_time": self.event_time.isoformat() if self.event_time else None
        }