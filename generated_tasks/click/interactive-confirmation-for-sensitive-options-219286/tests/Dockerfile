FROM python:3.13-slim@sha256:e48f59cdba69a3cbd9ed2cf0f348d90d45a8d350d98134cf1070bc106ee9ed90

RUN apt-get update && apt-get install -y --no-install-recommends less && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY repo/ /app/

RUN pip install -e . && \
    { python -c "import pytest" 2>/dev/null || pip install pytest==8.3.5; }

COPY test.sh grade.py expected.json /tests/
COPY feature/ /tests/feature/
COPY regression/ /tests/regression/
