import pytest
from datetime import datetime, UTC
from fastapi import HTTPException

from main.models.device import DeviceCreate, DeviceUpdate
from main.models.kafka.sensor_msg import SensorMsg
from main.common.enum.device import DeviceStatusEnum
from main.common.enum.sensor import SensorTypeEnum

def test_create_device(device_service, test_device_data):
    # Create device
    device = device_service.create_device(DeviceCreate(**test_device_data))
    
    # Verify device data
    assert device.type == test_device_data["type"]
    assert device.status == test_device_data["status"]
    assert device.token == test_device_data["token"]
    assert device.version == test_device_data["version"]
    assert device.firmware == test_device_data["firmware"]
    assert device.location == test_device_data["location"]
    assert device.is_active == test_device_data["is_active"]
    assert device.created_at is not None
    assert device.updated_at is not None

def test_get_device(device_service, test_device_data):
    # Create device
    created_device = device_service.create_device(DeviceCreate(**test_device_data))
    
    # Get device
    device = device_service.get_device(created_device.id)
    
    # Verify device data
    assert device.id == created_device.id
    assert device.type == test_device_data["type"]
    assert device.status == test_device_data["status"]

def test_get_nonexistent_device(device_service):
    # Try to get non-existent device
    with pytest.raises(HTTPException) as exc_info:
        device_service.get_device("nonexistent_id")
    assert exc_info.value.status_code == 404

def test_list_devices(device_service, test_device_data):
    # Create multiple devices
    device1 = device_service.create_device(DeviceCreate(**test_device_data))
    device2 = device_service.create_device(DeviceCreate(**test_device_data))
    
    # List devices
    devices = device_service.list_devices()
    
    # Verify list
    assert len(devices) >= 2
    assert any(d.id == device1.id for d in devices)
    assert any(d.id == device2.id for d in devices)

def test_list_devices_with_filters(device_service, test_device_data):
    # Create devices with different statuses
    active_device = device_service.create_device(DeviceCreate(**test_device_data))
    inactive_data = test_device_data.copy()
    inactive_data["is_active"] = False
    inactive_device = device_service.create_device(DeviceCreate(**inactive_data))
    
    # List active devices
    active_devices = device_service.list_devices(is_active=True)
    assert len(active_devices) >= 1
    assert any(d.id == active_device.id for d in active_devices)
    assert not any(d.id == inactive_device.id for d in active_devices)

def test_update_device(device_service, test_device_data):
    # Create device
    device = device_service.create_device(DeviceCreate(**test_device_data))
    
    # Update device
    update_data = {
        "status": DeviceStatusEnum.DISABLED,
        "location": "New Room"
    }
    updated_device = device_service.update_device(device.id, DeviceUpdate(**update_data))
    
    # Verify update
    assert updated_device.id == device.id
    assert updated_device.status == update_data["status"]
    assert updated_device.location == update_data["location"]
    assert updated_device.type == test_device_data["type"]  # Unchanged field

def test_delete_device(device_service, test_device_data):
    # Create device
    device = device_service.create_device(DeviceCreate(**test_device_data))
    
    # Delete device
    device_service.delete_device(device.id)
    
    # Verify deletion
    with pytest.raises(HTTPException) as exc_info:
        device_service.get_device(device.id)
    assert exc_info.value.status_code == 404

def test_store_device_data(device_service, test_device_data):
    # Create device
    device = device_service.create_device(DeviceCreate(**test_device_data))
    
    # Create sensor message
    sensor_msg = SensorMsg(
        device_id=device.id,
        sensor_type=SensorTypeEnum.TEMPERATURE,
        sensor_value=25.5,
        event_time=datetime.now(UTC)
    )
    
    # Store device data
    device_service.store_device_data(sensor_msg)
    
    # Get device data
    device_data = device_service.get_device_data(device.id)
    
    # Verify data
    assert len(device_data) > 0
    assert device_data[0].id == device.id
    assert device_data[0].data["sensor_type"] == sensor_msg.sensor_type
    assert device_data[0].data["value"] == sensor_msg.sensor_value 