# ONE image containing BOTH scripts — compose.yaml picks which one each
# service runs via `command:`.
FROM python:3.12-slim

# Print logs immediately instead of buffering (so `docker compose logs -f` is live)
ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY producer.py consumer.py ./

CMD ["python", "producer.py"]
