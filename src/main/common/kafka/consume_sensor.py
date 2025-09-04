from confluent_kafka import Consumer
from infra.kafka.base import BOOTSTRAP_SERVERS
import json
import threading

from models.kafka.sensor_msg import SensorMsg
from services.device_service import DeviceService

# Device Service 인스턴스 생성
device_service = DeviceService()

conf = {
    'bootstrap.servers': BOOTSTRAP_SERVERS,
    'group.id': 'deepcare-platform',
    'auto.offset.reset': 'earliest'
}

consumer = Consumer(conf)
consumer.subscribe(['sensor'])  # 사용할 토픽 이름

def consume_loop():
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print("❌ Sensor Topic Consumer error:", msg.error())
            continue
        try:
            data = json.loads(msg.value().decode('utf-8'))
            sensor_msg = SensorMsg(**data)
            print(f"[Inferencing] Topic Received message: {sensor_msg.to_dict()}")
            device_service.store_device_data(sensor_msg)
        except json.JSONDecodeError as e:
            continue