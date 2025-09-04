from confluent_kafka import Consumer
from infra.kafka.base import BOOTSTRAP_SERVERS
import json
import threading

from models.kafka.inferencing_msg import InferencingMsg
from services.emergency_service import EmergencyService

# EmergencyService 인스턴스 생성
emergency_service = EmergencyService()

conf = {
    'bootstrap.servers': BOOTSTRAP_SERVERS,
    'group.id': 'deepcare-platform',
    'auto.offset.reset': 'earliest'
}

consumer = Consumer(conf)
consumer.subscribe(['emergency'])  # 사용할 토픽 이름

def consume_loop():
    while True:
        msg = consumer.poll(1.0)
        if msg is None:
            continue
        if msg.error():
            print("❌ Inferencing Topic Consumer error:", msg.error())
            continue
        try:
            data = json.loads(msg.value().decode('utf-8'))
            inferencing_msg = InferencingMsg(**data)
            print(f"[Inferencing] Topic Received message: {inferencing_msg.to_dict()}")
            emergency_service.emergency_alert(inferencing_msg)
        except json.JSONDecodeError as e:
            continue