import pytest
from datetime import datetime, UTC
from fastapi import HTTPException

from main.models.sensor import SensorCreate, SensorUpdate, SensorData
from main.common.enum.sensor_status import SensorStatusEnum
from main.common.enum.sensor import SensorTypeEnum

def test_create_sensor(sensor_service, test_sensor_data):
    # Create sensor
    sensor = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    
    # Verify sensor data
    assert sensor.type == test_sensor_data["type"]
    assert sensor.status == test_sensor_data["status"]
    assert sensor.dependency == test_sensor_data["dependency"]
    assert sensor.dependency_id == test_sensor_data["dependency_id"]
    assert sensor.protocol == test_sensor_data["protocol"]
    assert sensor.created_at is not None

def test_get_sensor(sensor_service, test_sensor_data):
    # Create sensor
    created_sensor = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    
    # Get sensor
    sensor = sensor_service.get_sensor(created_sensor.id)
    
    # Verify sensor data
    assert sensor.id == created_sensor.id
    assert sensor.type == test_sensor_data["type"]
    assert sensor.status == test_sensor_data["status"]

def test_get_nonexistent_sensor(sensor_service):
    # Try to get non-existent sensor
    with pytest.raises(HTTPException) as exc_info:
        sensor_service.get_sensor(999)
    assert exc_info.value.status_code == 404

def test_list_sensors(sensor_service, test_sensor_data):
    # Create multiple sensors
    sensor1 = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    sensor2 = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    
    # List sensors
    sensors = sensor_service.list_sensors()
    
    # Verify list
    assert len(sensors) >= 2
    assert any(s.id == sensor1.id for s in sensors)
    assert any(s.id == sensor2.id for s in sensors)

def test_list_sensors_with_status(sensor_service, test_sensor_data):
    # Create sensors with different statuses
    enabled_sensor = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    disabled_data = test_sensor_data.copy()
    disabled_data["status"] = SensorStatusEnum.DISABLED
    disabled_sensor = sensor_service.create_sensor(SensorCreate(**disabled_data))
    
    # List enabled sensors
    enabled_sensors = sensor_service.list_sensors(status=SensorStatusEnum.ENABLED)
    assert len(enabled_sensors) >= 1
    assert any(s.id == enabled_sensor.id for s in enabled_sensors)
    assert not any(s.id == disabled_sensor.id for s in enabled_sensors)

def test_update_sensor(sensor_service, test_sensor_data):
    # Create sensor
    sensor = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    
    # Update sensor
    update_data = {
        "status": SensorStatusEnum.DISABLED,
        "protocol": "HTTP"
    }
    updated_sensor = sensor_service.update_sensor(sensor.id, SensorUpdate(**update_data))
    
    # Verify update
    assert updated_sensor.id == sensor.id
    assert updated_sensor.status == update_data["status"]
    assert updated_sensor.protocol == update_data["protocol"]
    assert updated_sensor.type == test_sensor_data["type"]  # Unchanged field

def test_delete_sensor(sensor_service, test_sensor_data):
    # Create sensor
    sensor = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    
    # Delete sensor
    sensor_service.delete_sensor(sensor.id)
    
    # Verify deletion
    with pytest.raises(HTTPException) as exc_info:
        sensor_service.get_sensor(sensor.id)
    assert exc_info.value.status_code == 404

def test_write_sensor_data(sensor_service, test_sensor_data):
    # Create sensor
    sensor = sensor_service.create_sensor(SensorCreate(**test_sensor_data))
    
    # Write sensor data
    sensor_data = SensorData(
        id=sensor.id,
        data=[25.5, 26.0, 25.8],
        timestamp=datetime.now(UTC)
    )
    sensor_service.write_sensor_data(sensor_data)
    
    # Get recent data
    recent_data = sensor_service.get_recent_data(str(sensor.id))
    
    # Verify data
    assert len(recent_data) > 0
    assert recent_data[0].id == str(sensor.id)
    assert recent_data[0].data == sensor_data.data 