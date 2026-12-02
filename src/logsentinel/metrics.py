from prometheus_client import CollectorRegistry, Gauge

from .models import SecurityEvent, SecurityAlert


def build_metrics(
    events: list[SecurityEvent],
    alerts: list[SecurityAlert],
    duration_seconds: float,
) -> CollectorRegistry:

    registry = CollectorRegistry()

    Gauge(
        "logsentinel_events_processed",
        "Number of security events processed",
        registry=registry,
    ).set(len(events))

    Gauge(
        "logsentinel_failed_logins",
        "Number of failed login attempts",
        registry=registry,
    ).set(sum(not event.success for event in events))

    Gauge(
        "logsentinel_successful_logins",
        "Number of successful login attempts",
        registry=registry,
    ).set(sum(event.success for event in events))

    Gauge(
        "logsentinel_alerts_generated",
        "Number of security alerts generated",
        registry=registry,
    ).set(len(alerts))

    alerts_by_rule = Gauge(
        "logsentinel_alerts_by_rule",
        "Number of security alerts by detection rule",
        ["rule_id"],
        registry=registry,
    )

    for rule_id in ("LS-001", "LS-002"):
        alerts_by_rule.labels(rule_id=rule_id).set(
            sum(alert.rule_id == rule_id for alert in alerts)
        )

    Gauge(
        "logsentinel_processing_duration_seconds",
        "Duration of security log processing in seconds",
        registry=registry,
    ).set(duration_seconds)

    return registry


def build_status_metrics(
    success: bool,
    success_timestamp: float | None = None,
    registry: CollectorRegistry | None = None,
) -> CollectorRegistry:

    if registry is None:
        registry = CollectorRegistry()

    Gauge(
        "logsentinel_last_run_success",
        "Whether the last execution was successful",
        registry=registry,
    ).set(int(success))

    if success and success_timestamp is not None:
        Gauge(
            "logsentinel_last_success_timestamp_seconds",
            "Unix timestamp of the last successful execution",
            registry=registry,
        ).set(success_timestamp)

    return registry
