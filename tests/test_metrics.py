from datetime import datetime

import pytest

from src.logsentinel.models import SecurityEvent, SecurityAlert
from src.logsentinel.metrics import build_metrics, build_status_metrics

@pytest.fixture
def sample_events():
    return [
        SecurityEvent(
            datetime(2026, 9, 8, 18, 0, 1),
            "admin",
            "203.0.113.42",
            False,
        ),
        SecurityEvent(
            datetime(2026, 9, 8, 18, 0, 2),
            "root",
            "203.0.113.42",
            False,
        ),
        SecurityEvent(
            datetime(2026, 9, 8, 18, 0, 3),
            "guest",
            "198.51.100.17",
            True,
        ),
    ]


@pytest.fixture
def sample_alerts():
    return [
        SecurityAlert(
            rule_id="LS-001",
            source_ip="203.0.113.42",
            failed_attempts=3,
            targeted_users={"admin", "root", "guest"},
        ),
        SecurityAlert(
            rule_id="LS-002",
            source_ip="203.0.113.42",
            failed_attempts=5,
            targeted_users={"root"},
        ),
    ]


@pytest.fixture
def sample_registry(sample_events, sample_alerts):
    return build_metrics(
        sample_events,
        sample_alerts,
        duration_seconds=0.25,
    )


def test_events_processed(sample_registry):
    assert sample_registry.get_sample_value(
        "logsentinel_events_processed"
    ) == 3


def test_failed_logins(sample_registry):
    assert sample_registry.get_sample_value(
        "logsentinel_failed_logins"
    ) == 2


def test_successful_logins(sample_registry):
    assert sample_registry.get_sample_value(
        "logsentinel_successful_logins"
    ) == 1


def test_alerts_generated(sample_registry):
    assert sample_registry.get_sample_value(
        "logsentinel_alerts_generated"
    ) == 2


def test_alerts_by_rule(sample_registry):
    assert sample_registry.get_sample_value(
        "logsentinel_alerts_by_rule",
        {"rule_id": "LS-001"},
    ) == 1

    assert sample_registry.get_sample_value(
        "logsentinel_alerts_by_rule",
        {"rule_id": "LS-002"},
    ) == 1


def test_processing_duration(sample_registry):
    assert sample_registry.get_sample_value(
        "logsentinel_processing_duration_seconds"
    ) == 0.25


def test_empty_input():
    registry = build_metrics([], [], duration_seconds=0.0)

    assert registry.get_sample_value(
        "logsentinel_events_processed"
    ) == 0

    assert registry.get_sample_value(
        "logsentinel_failed_logins"
    ) == 0

    assert registry.get_sample_value(
        "logsentinel_successful_logins"
    ) == 0

    assert registry.get_sample_value(
        "logsentinel_alerts_generated"
    ) == 0

    assert registry.get_sample_value(
        "logsentinel_alerts_by_rule",
        {"rule_id": "LS-001"},
    ) == 0

    assert registry.get_sample_value(
        "logsentinel_alerts_by_rule",
        {"rule_id": "LS-002"},
    ) == 0

    assert registry.get_sample_value(
        "logsentinel_processing_duration_seconds"
    ) == 0.0


def test_registry_isolation(sample_events, sample_alerts):
    first_registry = build_metrics(
        sample_events,
        sample_alerts,
        duration_seconds=0.25,
    )

    second_registry = build_metrics(
        [],
        [],
        duration_seconds=0.0,
    )

    assert first_registry is not second_registry

    assert first_registry.get_sample_value(
        "logsentinel_events_processed"
    ) == 3

    assert second_registry.get_sample_value(
        "logsentinel_events_processed"
    ) == 0

    assert first_registry.get_sample_value(
        "logsentinel_alerts_generated"
    ) == 2

    assert second_registry.get_sample_value(
        "logsentinel_alerts_generated"
    ) == 0

def test_successful_execution_status():
    registry = build_status_metrics(
        success=True,
        success_timestamp=1795968000.0,
    )

    assert registry.get_sample_value(
        "logsentinel_last_run_success"
    ) == 1.0

    assert registry.get_sample_value(
        "logsentinel_last_success_timestamp_seconds"
    ) == 1795968000.0


def test_failed_execution_status():
    registry = build_status_metrics(success=False)

    assert registry.get_sample_value(
        "logsentinel_last_run_success"
    ) == 0.0

    assert registry.get_sample_value(
        "logsentinel_last_success_timestamp_seconds"
    ) is None


def test_failed_execution_ignores_success_timestamp():
    registry = build_status_metrics(
        success=False,
        success_timestamp=1795968000.0,
    )

    assert registry.get_sample_value(
        "logsentinel_last_run_success"
    ) == 0.0

    assert registry.get_sample_value(
        "logsentinel_last_success_timestamp_seconds"
    ) is None

def test_combined_metrics_registry(sample_events, sample_alerts):
    registry = build_metrics(
        sample_events,
        sample_alerts,
        duration_seconds=0.25,
    )

    combined_registry = build_status_metrics(
        success=True,
        success_timestamp=1795968000.0,
        registry=registry,
    )

    assert combined_registry is registry

    assert registry.get_sample_value(
        "logsentinel_events_processed"
    ) == 3.0

    assert registry.get_sample_value(
        "logsentinel_alerts_generated"
    ) == 2.0

    assert registry.get_sample_value(
        "logsentinel_last_run_success"
    ) == 1.0

    assert registry.get_sample_value(
        "logsentinel_last_success_timestamp_seconds"
    ) == 1795968000.0
