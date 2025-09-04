from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List, Optional

from models.device import Device, DeviceCreate, DeviceUpdate, DeviceActivate, DeviceLocation, DeviceWeather
from services.device_service import DeviceService
from infra.postgres import base as database
from common.enum.device import DeviceStatusEnum

device_router = APIRouter(prefix="/api/device", tags=["device"])

@device_router.get("/token", response_model=str)
def get_token(
    db: Session = Depends(database.get_db)
) -> str:
    device_service = DeviceService(db)
    return device_service.generate_token()

@device_router.post("", response_model=Device, status_code=status.HTTP_201_CREATED)
def create_device(
    payload: DeviceCreate,
    db: Session = Depends(database.get_db)
) -> Device:
    device_service = DeviceService(db)
    return device_service.create_device(payload)

@device_router.post("/activate", response_model=Device, status_code=status.HTTP_201_CREATED)
def activate_device(
    payload: DeviceActivate,
    db: Session = Depends(database.get_db)
) -> Device:
    device_service = DeviceService(db)
    return device_service.activate_device(payload)

@device_router.get("/{device_id}", response_model=Device)
def get_device(
    device_id: int,
    db: Session = Depends(database.get_db)
) -> Device:
    device_service = DeviceService(db)
    return device_service.get_device(device_id)

@device_router.get("/{device_id}/weather")
def get_weather(
    device_id: int = None,
    db: Session = Depends(database.get_db)
) -> DeviceWeather:
    device_service = DeviceService(db)
    return device_service.get_weather(device_id)

@device_router.get("", response_model=List[Device])
def list_devices(
    skip: int = 0,
    limit: int = 100,
    status: Optional[DeviceStatusEnum] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(database.get_db)
) -> List[Device]:
    device_service = DeviceService(db)
    return device_service.list_devices(skip, limit, status, is_active)

@device_router.patch("/location", response_model=Device)
def update_device_location(
    payload: DeviceLocation,
    db: Session = Depends(database.get_db)
) -> Device:
    device_service = DeviceService(db)
    return device_service.update_device_location(payload)



@device_router.patch("/{device_id}", response_model=Device)
def update_device(
    device_id: int,
    payload: DeviceUpdate,
    db: Session = Depends(database.get_db)
) -> Device:
    device_service = DeviceService(db)
    return device_service.update_device(device_id, payload)

@device_router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_device(
    device_id: int,
    db: Session = Depends(database.get_db)
) -> None:
    device_service = DeviceService(db)
    device_service.delete_device(device_id)
