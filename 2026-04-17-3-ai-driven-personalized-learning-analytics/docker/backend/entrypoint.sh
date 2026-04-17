#!/bin/sh
set -e

python - <<'PY'
import os
import socket
import time

host = os.getenv("POSTGRES_HOST", "postgres")
port = int(os.getenv("POSTGRES_PORT", "5432"))
for _ in range(60):
    try:
        socket.create_connection((host, port), timeout=2).close()
        break
    except OSError:
        time.sleep(2)
else:
    raise SystemExit("Database connection timeout")
PY

python manage.py makemigrations accounts analytics recommendations --noinput
python manage.py migrate --noinput
python manage.py seed_demo

exec daphne -b 0.0.0.0 -p 8000 app.asgi:application
