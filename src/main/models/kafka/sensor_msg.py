from typing import List, Optional, Any
from datetime import datetime
from pydantic import BaseModel
from common.enum.sensor import SensorTypeEnum

class SensorMsgBase(BaseModel):
    pass

class SensorMsg(SensorMsgBase):
    device_id: str
    sensor_type: Optional[SensorTypeEnum] = None
    sensor_value: Optional[Any] = None
    event_time: Optional[datetime] = None
    
    def mapping_entity(self, device_id: str, sensor_type: SensorTypeEnum, sensor_value: Any, event_time: datetime) -> 'SensorMsg':
        return SensorMsg(
            device_id=device_id,
            sensor_type=sensor_type,
            sensor_value=sensor_value, 
            event_time=event_time
        )
    
    def mapping_entity_from_dict(self, data: dict) -> 'SensorMsg':
        return SensorMsg(
            device_id=str(data.get('device_id') if data.get('device_id') else ''),
            sensor_type=SensorTypeEnum(data.get('sensor_type')) if data.get('sensor_type') else None,
            sensor_value=data.get('sensor_value'),
            event_time=datetime.fromisoformat(data['event_time']) if data.get('event_time') else None
        )
    
    def to_dict(self) -> dict:
        return {
            "device_id": self.device_id,
            "sensor_type": self.sensor_type.value if self.sensor_type else None,
            "sensor_value": self.sensor_value,
            "event_time": self.event_time.isoformat() if self.event_time else None
        }