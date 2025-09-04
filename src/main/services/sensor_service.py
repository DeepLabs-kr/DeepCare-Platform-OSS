from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, UTC
from influxdb_client import Point

from models.sensor import SensorCreate, SensorUpdate, SensorOut, SensorData
from models.kafka.sensor_msg import SensorMsg
from infra.postgres import base as database
from infra.postgres import sensor as sensor_repository
from infra.influx.base import InfluxBase, INFLUXDB_BUCKET
from common.enum.sensor import SensorStatusEnum

class SensorService:
    def __init__(self, db: Session = Depends(database.get_db)):
        self.db = db

    def create_sensor(self, payload: SensorCreate) -> SensorOut:
        try:
            obj = sensor_repository.Sensor(
                **payload.model_dump(),
                created_at=datetime.now(UTC)
            )
            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)
            return SensorOut.model_validate(obj)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create sensor: {str(e)}"
            )

    def get_sensor(self, sensor_id: int) -> SensorOut:
        obj: Optional[sensor_repository.Sensor] = (
            self.db.query(sensor_repository.Sensor)
            .filter(sensor_repository.Sensor.id == sensor_id)
            .first()
        )
        if not obj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sensor not found"
            )
        return SensorOut.model_validate(obj)

    def list_sensors(
        self,
        skip: int = 0,
        limit: int = 100,
        dependency_id: Optional[int] = None,
        status: Optional[SensorStatusEnum] = None
    ) -> List[SensorOut]:
        query = self.db.query(sensor_repository.Sensor)
        if dependency_id:
            query = query.filter(sensor_repository.Sensor.dependency_id == dependency_id)
        if status:
            query = query.filter(sensor_repository.Sensor.status == status)
            
        sensors = query.offset(skip).limit(limit).all()
        for sensor in sensors:
            sensor.data = self.get_recent_data(sensor.id)
            
        return [SensorOut.model_validate(sensor) for sensor in sensors]

    def update_sensor(self, sensor_id: int, payload: SensorUpdate) -> SensorOut:
        obj = self.get_sensor(sensor_id)
        try:
            update_data = payload.model_dump(exclude_unset=True)
            for field, value in update_data.items():
                setattr(obj, field, value)
            
            self.db.commit()
            self.db.refresh(obj)
            return SensorOut.model_validate(obj)
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update sensor: {str(e)}"
            )

    def delete_sensor(self, sensor_id: int) -> None:
        obj = self.get_sensor(sensor_id)
        try:
            self.db.delete(obj)
            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete sensor: {str(e)}"
            )

    MEASUREMENT = "sensor_data"

    def write_sensor_data(self, payload: SensorData) -> None:
        try:
            point = Point(self.MEASUREMENT).tag("id", str(payload.id)).field("value", payload.data)
            InfluxBase.write_point(point)
            # Update stored_at timestamp in PostgreSQL
            sensor = self.get_sensor(payload.id)
            sensor.stored_at = datetime.now(UTC)
            # TODO: Sensor Data Emergency Event 처리

            self.db.commit()
        except Exception as e:
            self.db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to write sensor data: {str(e)}"
            )

    def get_recent_data(self, sensor_id: str, limit: int = 10) -> List[SensorData]:
        try:
            flux = (
                f'from(bucket: "{INFLUXDB_BUCKET}") '
                f'|> range(start: -30d) '
                f'|> filter(fn: (r) => r["_measurement"] == "{self.MEASUREMENT}") '
                f'|> filter(fn: (r) => r["_field"] == "value") '
                f'|> filter(fn: (r) => r["id"] == "{sensor_id}") '
                f'|> sort(columns: ["_time"], desc: true) '
                f'|> limit(n: 10)'
            )
            tables = InfluxBase.query(flux)
            
            result = []
            for table in tables:
                for record in table.records:
                    result.append(
                        SensorData(
                            id=record.values.get("id"),
                            data=record.get_value(),
                            timestamp=record.get_time()
                        )
                    )
            return result
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get recent sensor data: {str(e)}"
            )