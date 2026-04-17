import json
import os

import requests
from kafka import KafkaConsumer


KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
TOPIC = os.getenv("ACTIVITY_TOPIC", "student-activity")
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000/api/analytics/stream/ingest/")
ML_URL = os.getenv("ML_URL", "http://ml-service:8001/predict/performance")
SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN", "internal-token")

consumer = KafkaConsumer(
    TOPIC,
    bootstrap_servers=KAFKA_BOOTSTRAP,
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id="analytics-consumer",
    value_deserializer=lambda value: json.loads(value.decode("utf-8")),
)


for message in consumer:
    payload = message.value
    inference = requests.post(
        ML_URL,
        json={
            "student_id": payload["student_id"],
            "course_id": payload["course_id"],
            "total_time_spent": round(payload["duration_seconds"] / 60.0, 2),
            "clicks": payload["clicks"],
            "assessment_score": payload.get("score", 0),
        },
        timeout=15,
    ).json()
    payload.update(inference)
    requests.post(
        BACKEND_URL,
        json=payload,
        headers={"X-Service-Token": SERVICE_TOKEN},
        timeout=15,
    )
