FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY ai-service ./ai-service
COPY model ./model

RUN mkdir -p /app/model/saved_models && chown -R 10001:10001 /app
USER 10001:10001

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "--app-dir", "ai-service", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
