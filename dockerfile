# ── Base image with Python + Playwright pre-installed ─────────────
FROM mcr.microsoft.com/playwright/python:v1.56.0

WORKDIR /app

# ── Environment variables ─────────────────────────────────────────
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    TZ=Asia/Ho_Chi_Minh

# ── Set timezone ──────────────────────────────────────────────────
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# ── Create necessary directories ────────────────────────────────
RUN mkdir -p /app/reports

# ── Install Python dependencies ──────────────────────────────────
COPY requirements.txt /app/
RUN pip install --upgrade pip --no-cache-dir --root-user-action=ignore \
    && pip install --no-cache-dir -r requirements.txt --root-user-action=ignore \
    && playwright install --with-deps chromium \
    && rm -rf /root/.cache /tmp/* /var/tmp/* \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ── Copy project source code ────────────────────────────────────
COPY config/ /app/config/
COPY pages/ /app/pages/
COPY tests/ /app/tests/
COPY utils/ /app/utils/
COPY scheduler.py /app/
COPY setup_verify.py /app/
COPY pytest.ini /app/
COPY entrypoint.sh /app/

# ── Make entrypoint executable ───────────────────────────────────
RUN chmod +x /app/entrypoint.sh

# ── Volumes ───────────────────────────────────────────────────────
# Mount credentials at runtime (don't bake secrets into image)
# Mount reports to persist screenshots & CSV on host
VOLUME ["/app/config", "/app/reports"]

# ── Entrypoint (includes default command) ────────────────────────
ENTRYPOINT ["/app/entrypoint.sh"]
