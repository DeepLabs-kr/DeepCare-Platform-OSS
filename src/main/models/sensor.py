from typing import Optional, List, Any
from datetime import datetime
from pydantic import BaseModel
from common.enum.sensor import SensorTypeEnum, SensorStatusEnum, SensorDependencyTypeEnum

class SensorBase(BaseModel):
    dependency_type: Optional[SensorDependencyTypeEnum] = SensorDependencyTypeEnum.DEVICE
    dependency_id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None
    model: Optional[str] = None
    type: SensorTypeEnum
    data_name: Optional[str] = None
    data_unit: Optional[str] = None
    status: Optional[SensorStatusEnum] = None
    protocol: Optional[str] = None

class SensorCreate(SensorBase):
    """POST용 DTO (id, created_at 자동 생성)"""
    pass

class SensorUpdate(SensorBase):
    """PUT/PATCH용 DTO – 부분 업데이트 허용"""
    type: Optional[SensorTypeEnum] = None
    status: Optional[SensorStatusEnum] = None
    protocal: Optional[str] = None

class SensorOut(SensorBase):
    id: int
    created_at: datetime
    data: Optional[List[Any]] = None
    stored_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class SensorData(BaseModel):
    id: Optional[int] = None                    # Sensor ID         # Communication protocol (e.g., MQTT, HTTP)
    data : Optional[Any] = None                 # Sensor data (could be a list of readings from tsdb)  
    timestamp : Optional[datetime] = None      # Storage timestamp
    class Config:
        from_attributes = True
        
        







