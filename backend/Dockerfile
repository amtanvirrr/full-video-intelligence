FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HF_HOME=/models
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libgomp1 ca-certificates && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
RUN useradd --create-home --uid 10001 appuser && mkdir -p /tmp/fvi /models && chown -R appuser:appuser /tmp/fvi /models
USER appuser
ENV FVI_WORKDIR=/tmp/fvi FVI_WHISPER_MODEL=small FVI_MAX_UPLOAD_MB=250 FVI_MAX_DURATION_SECONDS=7200
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
