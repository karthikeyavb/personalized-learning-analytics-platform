# AI-Driven Personalized Learning Analytics Platform

Complete full-stack learning analytics platform with role-based dashboards, JWT authentication, ML-powered performance prediction, hybrid recommendations, Kafka event streaming, Spark-based alert generation, and Dockerized local deployment.

## 1. Architecture Diagram

```text
                           +----------------------+
                           |  Next.js Frontend    |
                           |  Student/Teacher/    |
                           |  Admin Dashboards    |
                           +----------+-----------+
                                      |
                       REST + JWT     |      WebSocket live updates
                                      v
                           +----------------------+
                           |   Django Backend     |
                           |  DRF + Channels      |
                           |  Auth / APIs / RBAC  |
                           +---+-----------+------+
                               |           |
                               |           +------------------+
                               |                              |
                               v                              v
                     +-------------------+           +------------------+
                     |   PostgreSQL      |           |      Redis       |
                     | users, metrics,   |           | cache, channels  |
                     | alerts, recs      |           | pub-sub          |
                     +-------------------+           +------------------+
                               |
                               v
                     +-------------------+
                     |  FastAPI ML       |
                     | prediction +      |
                     | hybrid recommend. |
                     +-------------------+

      LMS CSV Upload -----------------------> Django ingestion APIs
      Mock LMS Events -> Kafka -> Python Consumer -> ML Service -> Django updates
                                 |
                                 +-> Spark Structured Streaming -> Alert topic -> Django alerts
```

## 2. Services

- `frontend/`: Next.js 15 App Router UI with Tailwind and Recharts.
- `backend/`: Django REST API with JWT auth, role-based access, dashboards, websocket updates, privacy endpoint, and CSV ingestion.
- `ml-service/`: FastAPI ML microservice using `pandas`, `numpy`, and `scikit-learn`.
- `streaming/`: Kafka producer, analytics consumer, Spark streaming job, and alert consumer.
- `database/`: schema bootstrap and demo CSV dataset.
- `docker-compose.yml`: runs the full stack locally.

## 3. Core Features

- JWT auth with roles: `admin`, `teacher`, `student`
- Student data integration from CSV and streaming events
- Performance prediction with `RandomForestRegressor`
- Behavioral clustering with `KMeans`
- Hybrid recommendations with collaborative + content-based filtering
- At-risk alert system driven by Spark streaming
- Teacher, student, and admin dashboards
- GDPR-style anonymization endpoint
- ISO/IEC 27001 and ISO 21001 compliance touchpoints represented in the admin view

## 4. Local Run

```bash
docker-compose up --build
```

App URLs:

- Frontend: [http://localhost:3000](http://localhost:3000)
- Backend API: [http://localhost:8000](http://localhost:8000)
- ML Service: [http://localhost:8001](http://localhost:8001)

Demo accounts:

- `admin / admin1234`
- `teacher / teacher1234`
- `student1 / student1234`
- `student2 / student1234`
- `student3 / student1234`

## 5. Key API Routes

Authentication:

- `POST /api/auth/signup/`
- `POST /api/auth/login/`
- `POST /api/auth/refresh/`
- `GET /api/auth/me/`

Analytics:

- `GET /api/analytics/courses/`
- `POST /api/analytics/upload-csv/`
- `GET /api/analytics/dashboard/student/`
- `GET /api/analytics/dashboard/teacher/`
- `GET /api/analytics/dashboard/admin/`
- `POST /api/analytics/stream/ingest/`
- `POST /api/analytics/privacy/anonymize/<student_id>/`

Recommendations:

- `GET /api/recommendations/`
- `POST /api/recommendations/refresh/`
- `POST /api/recommendations/refresh/<student_id>/`

WebSocket:

- `ws://localhost:8000/ws/updates/`

## 6. ML Details

- Performance prediction uses activity and progress features:
  - `total_time_spent`
  - `clicks`
  - `engagement_score`
  - `progress`
- Clustering segments learners into:
  - `steady`
  - `focused`
  - `needs_support`
- Recommendation engine combines:
  - collaborative filtering from peer course performance
  - content-based similarity from course tags and descriptions

## 7. Streaming Flow

1. `streaming/producer/producer.py` emits mock student activity to Kafka topic `student-activity`.
2. `streaming/consumer/consumer.py` consumes events, requests ML predictions, and posts enriched records into Django.
3. `streaming/spark/stream_processor.py` reads the same activity topic in real time and publishes risk alerts to `student-alerts`.
4. `streaming/consumer/alert_consumer.py` forwards Spark alerts into Django so dashboards update live.

## 8. Frontend Views

- Student dashboard:
  - progress prediction graph
  - live risk signal
  - adaptive learning path visualization
- Teacher dashboard:
  - class analytics trend
  - at-risk student alert cards
- Admin dashboard:
  - system usage
  - privacy and standards overview

## 9. Sample Data

- LMS-style CSV: [database/seeds/students.csv](./database/seeds/students.csv)
- ML training datasets:
  - [ml-service/data/courses.csv](./ml-service/data/courses.csv)
  - [ml-service/data/student_metrics.csv](./ml-service/data/student_metrics.csv)

## 10. Notes

- Backend startup automatically runs `makemigrations`, `migrate`, and `seed_demo`.
- Frontend intentionally ships with a polished dashboard-style UI and built-in dark/light mode toggle.
- The system is designed for local evaluation and extensibility into a larger multi-institution deployment.
