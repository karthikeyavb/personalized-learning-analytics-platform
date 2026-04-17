import json
import os
import random
import time
from datetime import datetime, timezone

from kafka import KafkaProducer


KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP", "kafka:9092")
TOPIC = os.getenv("ACTIVITY_TOPIC", "student-activity")

producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP,
    value_serializer=lambda value: json.dumps(value).encode("utf-8"),
)


students = [1, 2, 3]
courses = [1, 2, 3]
event_types = ["lesson_view", "quiz_submission", "resource_click"]


while True:
    student_id = random.choice(students)
    course_id = random.choice(courses)
    duration = random.randint(120, 900)
    clicks = random.randint(5, 35)
    score = random.randint(45, 95) if random.random() > 0.4 else 0

    payload = {
        "student_id": student_id,
        "course_id": course_id,
        "event_type": random.choice(event_types),
        "duration_seconds": duration,
        "clicks": clicks,
        "score": score,
        "event_time": datetime.now(timezone.utc).isoformat(),
        "metadata": {"source": "mock-lms", "device": random.choice(["web", "mobile", "tablet"])},
    }
    producer.send(TOPIC, payload)
    producer.flush()
    time.sleep(5)
