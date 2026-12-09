import os

from urllib.parse import urlsplit, urlunsplit

from fastapi import FastAPI

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
    OTLPSpanExporter,
)
from opentelemetry.instrumentation.fastapi import (
    FastAPIInstrumentor,
)
from opentelemetry.instrumentation.psycopg import (
    PsycopgInstrumentor,
)


def sanitize_url(url: str) -> str:
    """Remove query parameters and fragments from URLs."""

    parts = urlsplit(url)

    return urlunsplit(
        (
            parts.scheme,
            parts.netloc,
            parts.path,
            "",
            "",
        )
    )


def sanitize_http_attributes(span, scope) -> None:
    """Prevent HTTP query values from appearing in traces."""

    if span is None or not span.is_recording():
        return

    attributes = span.attributes or {}

    for key in ("http.url", "url.full", "http.target"):
        value = attributes.get(key)

        if isinstance(value, str):
            span.set_attribute(key, sanitize_url(value))

    if "url.query" in attributes:
        span.set_attribute("url.query", "[REDACTED]")


def configure_telemetry(app: FastAPI) -> None:
    """Configure optional distributed tracing."""

    enabled = os.getenv(
        "LOGSENTINEL_TRACING_ENABLED", "false"
    ).lower() == "true"

    if not enabled:
        return

    resource = Resource.create(
        {
            "service.name": "logsentinel-api",
            "service.version": app.version,
            "deployment.environment.name": "development",
        }
    )

    provider = TracerProvider(resource=resource)

    exporter = OTLPSpanExporter(
        endpoint=os.getenv(
            "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
            "http://127.0.0.1:4318/v1/traces",
        ),
        timeout=5,
    )

    provider.add_span_processor(
        BatchSpanProcessor(exporter)
    )

    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=provider,
        excluded_urls=r"/(health|ready)$",
        server_request_hook=sanitize_http_attributes,
    )

    PsycopgInstrumentor().instrument(
        tracer_provider=provider,
        capture_parameters=False,
        enable_commenter=False,
    )
