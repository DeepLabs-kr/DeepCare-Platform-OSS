from confluent_kafka import Producer
from infra.kafka.base import BOOTSTRAP_SERVERS
import json, logging

logger = logging.getLogger(__name__)

conf = {
    'bootstrap.servers': BOOTSTRAP_SERVERS
}

producer = Producer(conf)

def delivery_report(err, msg):
    if err is not None:
        logger.error('❌ Message delivery failed:', err)
    else:
        logger.info(f'✅ Message delivered to {msg.topic()} [{msg.partition()}]')

def produce_message(key: str, value: dict):
    producer.produce(
        topic='command',
        key=key,
        value=json.dumps(value),
        callback=delivery_report
    )
    producer.flush()  # 즉시 전송
