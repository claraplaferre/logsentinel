FROM cr.jaegertracing.io/jaegertracing/jaeger@sha256:3823829974ccfc2485d2e48b165579091f32295022ae80ca49704e2f4834116e

USER root

RUN apk upgrade --no-cache \
    busybox \
    busybox-binsh \
    ssl_client \
    libcrypto3 \
    libssl3 \
    musl \
    musl-utils \
    zlib

USER 10001:10001
