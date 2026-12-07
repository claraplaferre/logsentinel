FROM postgres@sha256:1eff563f6c868b9b433566e9f3cf6e5c79fbd3b95bf70ec7277d376cdbfc50d7

RUN apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade \
        libpam-modules \
        libpam-modules-bin \
        libpam-runtime \
        libpam0g \
        libzstd1 \
        zlib1g \
        zstd \
    && rm -rf /var/lib/apt/lists/*
