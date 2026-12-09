from unittest.mock import Mock, patch

import pytest

from fastapi import FastAPI

from src.logsentinel.api.telemetry import (
    configure_telemetry,
    sanitize_http_attributes,
    sanitize_url,
)


@pytest.mark.parametrize(
    "original, expected",
    [
        (
            "http://localhost:8000/events?username=admin",
            "http://localhost:8000/events",
        ),
        (
            "/events?source_ip=203.0.113.42",
            "/events",
        ),
        (
            "/events?username=admin&success=false",
            "/events",
        ),
        (
            "/events",
            "/events",
        ),
        (
            "/events?username=admin#fragment",
            "/events",
        ),
        (
            "http://localhost:8000/statistics?run_id=11",
            "http://localhost:8000/statistics",
        ),
    ],
)
def test_sanitize_url(original, expected):
    assert sanitize_url(original) == expected


def test_sanitize_http_attributes():
    span = Mock()
    span.is_recording.return_value = True

    span.attributes = {
        "http.url": "http://localhost/events?username=admin",
        "url.full": "http://localhost/events?username=admin",
        "http.target": "/events?username=admin",
        "url.query": "username=admin",
        "http.method": "GET",
    }

    sanitize_http_attributes(span, {})

    span.set_attribute.assert_any_call(
        "http.url", "http://localhost/events"
    )

    span.set_attribute.assert_any_call(
        "url.full", "http://localhost/events"
    )

    span.set_attribute.assert_any_call(
        "http.target", "/events"
    )

    span.set_attribute.assert_any_call(
        "url.query", "[REDACTED]"
    )

    assert span.set_attribute.call_count == 4


def test_non_recording_span():
    span = Mock()
    span.is_recording.return_value = False

    sanitize_http_attributes(span, {})

    span.set_attribute.assert_not_called()


def test_missing_span():
    sanitize_http_attributes(None, {})


def test_tracing_disabled_by_default(monkeypatch):
    monkeypatch.delenv(
        "LOGSENTINEL_TRACING_ENABLED",
        raising=False,
    )

    with patch(
        "src.logsentinel.api.telemetry.TracerProvider"
    ) as provider:

        configure_telemetry(FastAPI())

        provider.assert_not_called()


def test_tracing_explicitly_disabled(monkeypatch):
    monkeypatch.setenv(
        "LOGSENTINEL_TRACING_ENABLED",
        "false",
    )

    with patch(
        "src.logsentinel.api.telemetry.TracerProvider"
    ) as provider:

        configure_telemetry(FastAPI())

        provider.assert_not_called()
