from unittest.mock import patch

from prometheus_client import CollectorRegistry

from src.logsentinel.publisher import (
    publish_metrics,
    publish_failure_metrics,
)

import pytest
from urllib.error import URLError

def test_publish_metrics():
    registry = CollectorRegistry()
    gateway = "http://localhost:9091"

    with patch(
        "src.logsentinel.publisher.push_to_gateway"
    ) as mock_push:

        publish_metrics(registry, gateway)

        mock_push.assert_called_once_with(
            gateway,
            job="logsentinel",
            registry=registry,
            timeout=5,
        )


def test_publish_failure_metrics():
    registry = CollectorRegistry()
    gateway = "http://localhost:9091"

    with patch(
        "src.logsentinel.publisher.pushadd_to_gateway"
    ) as mock_push:

        publish_failure_metrics(registry, gateway)

        mock_push.assert_called_once_with(
            gateway,
            job="logsentinel",
            registry=registry,
            timeout=5,
        )

def test_publish_metrics_connection_failure():
    registry = CollectorRegistry()
    gateway = "http://localhost:9091"

    with patch(
        "src.logsentinel.publisher.push_to_gateway",
        side_effect=URLError("Connection refused"),
    ):
        with pytest.raises(URLError):
            publish_metrics(registry, gateway)


def test_publish_failure_metrics_connection_failure():
    registry = CollectorRegistry()
    gateway = "http://localhost:9091"

    with patch(
        "src.logsentinel.publisher.pushadd_to_gateway",
        side_effect=URLError("Connection refused"),
    ):
        with pytest.raises(URLError):
            publish_failure_metrics(registry, gateway)
