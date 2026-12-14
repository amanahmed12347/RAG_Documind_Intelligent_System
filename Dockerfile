# DocuMind RAG backend
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=8080

WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --upgrade pip && \
    python -m pip install -r requirements.txt

COPY . .

RUN SECRET_KEY=build-only-not-a-real-secret \
    JWT_SECRET=build-only-not-a-real-secret \
    python manage.py collectstatic --noinput

EXPOSE 8080

# A single worker keeps the file-backed vector store consistent. Threads still
# allow concurrent requests and the SSE streaming endpoint.
CMD ["sh", "-c", "gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 4 --timeout 300 --access-logfile - --error-logfile -"]
