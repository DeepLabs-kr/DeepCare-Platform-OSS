import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from datetime import datetime, UTC

from main.infra.postgres import base as database
from main.infra.postgres import sensor as sensor_repository
from main.infra.postgres import device as device_repository
from main.services.sensor_service import SensorService
from main.services.device_service import DeviceService
from main.common.enum.sensor_status import SensorStatusEnum
from main.common.enum.device import DeviceStatusEnum
from main.common.enum.sensor import SensorTypeEnum

# Test database URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="session")
def engine():
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
    )
    database.Base.metadata.create_all(bind=engine)
    yield engine
    database.Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session(engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.rollback()
        session.close()

@pytest.fixture
def sensor_service(db_session):
    return SensorService(db_session)

@pytest.fixture
def device_service(db_session):
    return DeviceService(db_session)

@pytest.fixture
def test_sensor_data():
    return {
        "type": SensorTypeEnum.TEMPERATURE,
        "status": SensorStatusEnum.ENABLED,
        "dependency": "test_device",
        "dependency_id": 1,
        "protocol": "MQTT"
    }

@pytest.fixture
def test_device_data():
    return {
        "type": "CareTree",
        "status": DeviceStatusEnum.ENABLED,
        "token": "test_token",
        "version": "1.0.0",
        "firmware": "1.0.0",
        "location": "Test Room",
        "is_active": True
    } 