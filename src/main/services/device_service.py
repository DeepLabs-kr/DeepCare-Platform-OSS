from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, UTC
import uuid
from zoneinfo import ZoneInfo
from models.device import DeviceCreate, DeviceUpdate, Device, DeviceActivate, DeviceLocation, DeviceWeather
from models.kafka.sensor_msg import SensorMsg
from infra.postgres import base as database
from infra.postgres import device as device_repository
from services.weather_service import WeatherService
from common.enum.device import DeviceStatusEnum

class DeviceService:
    def __init__(self, db: Session = Depends(database.get_db)):
        self.db = db
        self.weather_service = WeatherService(db)

    def generate_token(self) -> str:
        return str(uuid.uuid4())
    
    def create_device(self, payload: DeviceCreate) -> Device:
        try:
            obj = device_repository.Device(
                **payload.model_dump(),
                created_at=datetime.now(ZoneInfo("Asia/Seoul")),
                updated_at=datetime.now(ZoneInfo("Asia/Seoul"))
            )
            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)
            return Device.model_validate(obj)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create device: {str(e)}"
            )
    def activate_device(self, payload: DeviceActivate) -> Device:
        try:
            """TODO : Validate User Id And Mapping Device-User"""
            obj = self.get_device_by_token(payload.token)
            if obj is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Device Token : {payload.token} is not Registed"
                )
            obj.name = payload.name
            obj.status = DeviceStatusEnum.ACTIVE
            obj.updated_at = datetime.now(ZoneInfo("Asia/Seoul"))
            obj.is_active = True
            self.db.commit()
            self.db.refresh(obj)
            return Device.model_validate(obj)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to activate device: {str(e)}"
            )

    def get_device(self, device_id: int) -> Optional[device_repository.Device]:
        obj: Optional[device_repository.Device] = (
            self.db.query(device_repository.Device)
            .filter(device_repository.Device.id == device_id)
            .first()
        )
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Device not found"
            )
        return obj
    
    def get_device_by_token(self, token: str) -> Optional[device_repository.Device]:
        return (
            self.db.query(device_repository.Device)
            .filter(device_repository.Device.token == token)
            .first()
        )
    
    def list_devices(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[DeviceStatusEnum] = None,
        is_active: Optional[bool] = None
    ) -> List[Device]:
        query = self.db.query(device_repository.Device)
        
        if status:
            query = query.filter(device_repository.Device.status == status)
        if is_active is not None:
            query = query.filter(device_repository.Device.is_active == is_active)
            
        devices = query.offset(skip).limit(limit).all()
        return [Device.model_validate(device) for device in devices]

    def update_device_location(self, payload: DeviceLocation) -> Device:
        obj = None
        if payload.id is not None:
            obj = self.get_device(payload.id)
        elif payload.token is not None:
            obj = self.get_device_by_token(payload.token)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid request"
            )
        try:
            obj.latitude = payload.latitude
            obj.longitude = payload.longitude
            obj.location = self.weather_service.get_address_by_latlon(payload.latitude, payload.longitude)
            obj.updated_at = datetime.now(ZoneInfo("Asia/Seoul"))
            print(obj)
            self.db.commit()
            self.db.refresh(obj)
            return Device.model_validate(obj)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update device location: {str(e)}"
            )

    def get_weather(self, id: Optional[int] = None) -> DeviceWeather:
        obj = None
        if id is not None:
            obj = self.get_device(id)
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid request"
            )
        weather = self.weather_service.get_weather_ko(obj.latitude, obj.longitude)
        return weather
            
    def update_device(self, device_id: int, payload: DeviceUpdate) -> Device:
        obj = self.get_device(device_id)
        try:
            update_data = payload.model_dump(exclude_unset=True)
            update_data['updated_at'] = datetime.now(ZoneInfo("Asia/Seoul"))
            
            for field, value in update_data.items():
                setattr(obj, field, value)
            
            self.db.commit()
            self.db.refresh(obj)
            return Device.model_validate(obj)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update device: {str(e)}"
            )

    def delete_device(self, device_id: str) -> None:
        obj = self.get_device(device_id)
        try:
            self.db.delete(obj)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete device: {str(e)}"
            )

    def store_device_data(self, msg: SensorMsg) -> None:
        try:
            # Validate device exists
            device = self.get_device(msg.device_id)
            
            # Update device status and last data timestamp
            device.status = DeviceStatusEnum.ACTIVE
            device.updated_at = datetime.now(ZoneInfo("Asia/Seoul"))
            
            # Store sensor data
            sensor_data = device_repository.SensorData(
                device_id=msg.device_id,
                sensor_type=msg.sensor_type,
                value=msg.sensor_value,
                created_at=msg.event_time or datetime.now(ZoneInfo("Asia/Seoul"))
            )
            
            self.db.add(sensor_data)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to store device data: {str(e)}"
            )
