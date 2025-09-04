from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List, Optional

from models.sensor import SensorCreate, SensorUpdate, SensorOut, SensorData
from services.sensor_service import SensorService
from infra.postgres import base as database

sensor_router = APIRouter(prefix="/api/sensor", tags=["sensor"])

@sensor_router.post("", response_model=SensorOut, status_code=status.HTTP_201_CREATED)
def create_sensor(
    payload: SensorCreate,
    db: Session = Depends(database.get_db)
) -> SensorOut:
    sensor_service = SensorService(db)
    return sensor_service.create_sensor(payload)

@sensor_router.post("/bulk", response_model=List[SensorOut], status_code=status.HTTP_201_CREATED)
def create_sensors_bulk(
    sensors: List[SensorCreate],
    db: Session = Depends(database.get_db)
) -> List[SensorOut]:
    sensor_service = SensorService(db)
    result = []
    for sensor in sensors:
        result.append(sensor_service.create_sensor(sensor))
    return result

@sensor_router.get("/{sensor_id}", response_model=SensorOut)
def get_sensor(
    sensor_id: int,
    db: Session = Depends(database.get_db)
) -> SensorOut:
    sensor_service = SensorService(db)
    return sensor_service.get_sensor(sensor_id)

@sensor_router.get("", response_model=List[SensorOut])
def list_sensors(
    skip: int = 0,
    limit: int = 100,
    dependency_id: Optional[int] = None,
    db: Session = Depends(database.get_db)
) -> List[SensorOut]:
    sensor_service = SensorService(db)
    return sensor_service.list_sensors(skip, limit, dependency_id)

@sensor_router.patch("/{sensor_id}", response_model=SensorOut)
def update_sensor(
    sensor_id: int,
    payload: SensorUpdate,
    db: Session = Depends(database.get_db)
) -> SensorOut:
    sensor_service = SensorService(db)
    return sensor_service.update_sensor(sensor_id, payload)


@sensor_router.delete("/{sensor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_sensor(
    sensor_id: int,
    db: Session = Depends(database.get_db)
) -> None:
    sensor_service = SensorService(db)
    sensor_service.delete_sensor(sensor_id)

@sensor_router.post("/data", response_model=dict)
def store_sensor_data(
    payload: SensorData,
    db: Session = Depends(database.get_db)
) -> dict:
    sensor_service = SensorService(db)
    entity = sensor_service.write_sensor_data(payload)
    return {"success": "true", "message": "요청에 성공하였습니다.", "entity": entity}

@sensor_router.get("/{sensor_id}/data", response_model=List[SensorData])
def get_sensor_data(
    sensor_id: int,
    db: Session = Depends(database.get_db)
) -> List[SensorData]:
    sensor_service = SensorService(db)
    return sensor_service.get_recent_data(sensor_id, db)


