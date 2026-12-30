FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
ENV VITE_API_BASE_URL=/api/v1
RUN npm run build

FROM python:3.13-slim-bookworm
WORKDIR /srv
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 APP_ENV=production FLASK_DEBUG=0
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 libglib2.0-0 libgl1 && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip check
COPY backend/app app
COPY backend/migrations migrations
COPY backend/run.py .
COPY --from=ui /ui/dist public
RUN useradd --create-home analyzer && mkdir instance && chown analyzer instance
USER analyzer
CMD ["sh", "-c", "exec waitress-serve --listen=0.0.0.0:${PORT:-5000} --max-request-body-size=5308416 run:app"]
