# One container: FastAPI API + built React app (assignment requirement).
FROM node:22-bookworm-slim AS frontend
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-bookworm-slim
WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

COPY backend/ /app/backend/
COPY sample_data/ /app/sample_data/
COPY --from=frontend /build/frontend/dist /app/frontend/dist

ENV PYTHONPATH=/app/backend
ENV DATA_DIR=/data
ENV STATIC_DIR=/app/frontend/dist
ENV SEED_SAMPLE_PROJECT=true

EXPOSE 8080
VOLUME ["/data"]

WORKDIR /app/backend
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]