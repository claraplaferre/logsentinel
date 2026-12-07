FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade \
        libzstd1 \
        libssl3t64 \
        openssl \
        openssl-provider-legacy \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./

RUN python -m pip install --no-cache-dir -r requirements.txt \
    && python -m pip uninstall -y pip

RUN groupadd --gid 10001 logsentinel \
    && useradd --uid 10001 \
        --gid 10001 \
        --no-create-home \
        --shell /usr/sbin/nologin \
        logsentinel

COPY src/ ./src/
COPY data/ ./data/

USER 10001:10001

CMD ["python", "-m", "src.logsentinel.main"]
