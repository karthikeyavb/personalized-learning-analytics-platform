import json
import os

import requests
from kafka import KafkaConsumer


KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
TOPIC = os.getenv("ALERT_TOPIC", "student-alerts")
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000/api/analytics/stream/ingest/")
SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN", "internal-token")

consumer = KafkaConsumer(
    TOPIC,
    bootstrap_servers=KAFKA_BOOTSTRAP,
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="alert-consumer",
    value_deserializer=lambda value: json.loads(value.decode("utf-8")),
)


for message in consumer:
    requests.post(
        BACKEND_URL,
        json=message.value,
        headers={"X-Service-Token": SERVICE_TOKEN},
        timeout=15,
    )
