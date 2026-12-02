from prometheus_client import (
    CollectorRegistry,
    push_to_gateway,
    pushadd_to_gateway,
)


def publish_metrics(
    registry: CollectorRegistry,
    gateway: str,
) -> None:

    push_to_gateway(
        gateway,
        job="logsentinel",
        registry=registry,
        timeout=5,
    )


def publish_failure_metrics(
    registry: CollectorRegistry,
    gateway: str,
) -> None:

    pushadd_to_gateway(
        gateway,
        job="logsentinel",
        registry=registry,
        timeout=5,
    )
