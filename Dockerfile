
FROM python:3.10-alpine AS builder

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN apk add --no-cache build-base postgresql-dev

COPY requirements.txt .

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

FROM python:3.10-alpine AS runtime

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /app

RUN apk add --no-cache libpq && \
    addgroup -S appuser && \
    adduser -S appuser -G appuser

COPY --from=builder /opt/venv /opt/venv

COPY manage.py .
COPY FinalProject ./FinalProject
COPY movies ./movies
COPY static ./static

RUN mkdir -p /app/media && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["gunicorn", "FinalProject.wsgi:application", "--bind", "0.0.0.0:8000"]

