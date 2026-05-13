# --- Build stage ---
FROM python:3.11-slim AS builder

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential libffi-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# --- Runtime stage ---
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg libopus0 libsodium23 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -r -s /bin/false botuser

COPY --from=builder /install /usr/local
WORKDIR /app
COPY bot.py player.py config.py ./

# Установка прав для пользователя
RUN chown -R botuser:botuser /app

USER botuser
# -O для оптимизации байт-кода
ENTRYPOINT ["python", "-O", "bot.py"]
