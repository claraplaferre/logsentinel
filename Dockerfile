FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --only-upgrade libzstd1 \
    && rm -rf /var/lib/apt/lists/* \
    && python -m pip uninstall -y pip

RUN groupadd --gid 10001 logsentinel \
    && useradd --uid 10001 \
        --gid 10001 \
        --no-create-home \
        --shell /usr/sbin/nologin \
        logsentinel

WORKDIR /app

COPY src/ ./src/
COPY data/ ./data/

USER 10001:10001

CMD ["python", "-m", "src.logsentinel.main"]
