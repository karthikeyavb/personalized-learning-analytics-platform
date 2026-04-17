FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY streaming/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir kafka-python==2.0.2 requests==2.32.3

COPY streaming /app
