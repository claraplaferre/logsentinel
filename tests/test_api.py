from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from src.logsentinel.api import repository
from src.logsentinel.api.dependencies import get_database
from src.logsentinel.api.main import app
from src.logsentinel.api.schemas import StatisticsResponse


@pytest.fixture
def client():
    app.dependency_overrides[get_database] = lambda: Mock()

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def sample_run():
    return {
        "run_id": 11,
        "executed_at": "2026-12-07T07:00:39Z",
        "status": "success",
        "duration_seconds": 0.0207,
    }


@pytest.fixture
def sample_event():
    return {
        "event_id": 1,
        "run_id": 11,
        "timestamp": "2026-12-07T07:00:00",
        "username": "admin",
        "source_ip": "203.0.113.42",
        "success": False,
    }


@pytest.fixture
def sample_alert():
    return {
        "alert_id": 9,
        "run_id": 11,
        "rule_id": "LS-001",
        "source_ip": "203.0.113.42",
        "failed_attempts": 5,
        "targeted_users": ["admin", "root"],
    }


@pytest.fixture
def sample_statistics():
    return {
        "run_id": 11,
        "total_events": 15,
        "failed_logins": 13,
        "successful_logins": 2,
        "failed_login_rate": 86.67,
        "total_alerts": 2,
    }


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness(client, monkeypatch):
    check = Mock()
    monkeypatch.setattr(repository, "check_database", check)

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}
    check.assert_called_once()


def test_list_runs(client, monkeypatch, sample_run):
    monkeypatch.setattr(
        repository,
        "list_runs",
        Mock(return_value={
            "items": [sample_run],
            "limit": 50,
            "offset": 0,
            "total": 1,
        }),
    )

    response = client.get("/api/v1/runs")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["run_id"] == 11


def test_get_run(client, monkeypatch, sample_run):
    monkeypatch.setattr(
        repository,
        "get_run",
        Mock(return_value=sample_run),
    )

    response = client.get("/api/v1/runs/11")

    assert response.status_code == 200
    assert response.json()["run_id"] == 11
    assert response.json()["status"] == "success"


def test_run_not_found(client, monkeypatch):
    monkeypatch.setattr(
        repository,
        "get_run",
        Mock(return_value=None),
    )

    response = client.get("/api/v1/runs/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Run not found."


def test_events_filters(client, monkeypatch, sample_event):
    query = Mock(return_value={
        "items": [sample_event],
        "limit": 10,
        "offset": 2,
        "total": 3,
    })

    monkeypatch.setattr(repository, "list_events", query)

    response = client.get(
        "/api/v1/events",
        params={
            "run_id": 11,
            "success": "false",
            "source_ip": "203.0.113.42",
            "username": "admin",
            "limit": 10,
            "offset": 2,
        },
    )

    assert response.status_code == 200
    assert response.json()["items"][0]["success"] is False
    assert response.json()["total"] == 3

    arguments = query.call_args.kwargs

    assert arguments["run_id"] == 11
    assert arguments["success"] is False
    assert arguments["source_ip"] == "203.0.113.42"
    assert arguments["username"] == "admin"
    assert arguments["limit"] == 10
    assert arguments["offset"] == 2


def test_empty_events(client, monkeypatch):
    monkeypatch.setattr(
        repository,
        "list_events",
        Mock(return_value={
            "items": [],
            "limit": 50,
            "offset": 0,
            "total": 0,
        }),
    )

    response = client.get("/api/v1/events")

    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0


def test_alert_filters(client, monkeypatch, sample_alert):
    query = Mock(return_value={
        "items": [sample_alert],
        "limit": 50,
        "offset": 0,
        "total": 1,
    })

    monkeypatch.setattr(repository, "list_alerts", query)

    response = client.get(
        "/api/v1/alerts",
        params={"run_id": 11, "rule_id": "LS-001"},
    )

    assert response.status_code == 200
    assert response.json()["items"][0]["rule_id"] == "LS-001"
    assert query.call_args.kwargs["run_id"] == 11
    assert query.call_args.kwargs["rule_id"] == "LS-001"


def test_get_alert(client, monkeypatch, sample_alert):
    monkeypatch.setattr(
        repository,
        "get_alert",
        Mock(return_value=sample_alert),
    )

    response = client.get("/api/v1/alerts/9")

    assert response.status_code == 200
    assert response.json()["targeted_users"] == [
        "admin", "root"
    ]


def test_alert_not_found(client, monkeypatch):
    monkeypatch.setattr(
        repository,
        "get_alert",
        Mock(return_value=None),
    )

    response = client.get("/api/v1/alerts/999999")

    assert response.status_code == 404


def test_statistics(client, monkeypatch, sample_statistics):
    monkeypatch.setattr(
        repository,
        "get_statistics",
        Mock(return_value=sample_statistics),
    )

    response = client.get(
        "/api/v1/statistics",
        params={"run_id": 11},
    )

    assert response.status_code == 200
    assert response.json() == sample_statistics


def test_statistics_not_found(client, monkeypatch):
    monkeypatch.setattr(
        repository,
        "get_statistics",
        Mock(return_value=None),
    )

    response = client.get(
        "/api/v1/statistics?run_id=999999"
    )

    assert response.status_code == 404


@pytest.mark.parametrize("endpoint", [
    "/api/v1/events?limit=0",
    "/api/v1/events?limit=101",
    "/api/v1/events?offset=-1",
    "/api/v1/events?offset=100001",
    "/api/v1/events?source_ip=invalid",
    "/api/v1/events?success=invalid",
    "/api/v1/events?run_id=0",
    "/api/v1/events?username=",
    "/api/v1/alerts?rule_id=",
    "/api/v1/runs/0",
    "/api/v1/alerts/-1",
    "/api/v1/statistics",
    "/api/v1/statistics?run_id=0",
])
def test_invalid_requests(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 422


def test_write_method_not_allowed(client):
    response = client.post(
        "/api/v1/events",
        json={"username": "admin"},
    )

    assert response.status_code == 405


def test_openapi_documentation(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    assert len(paths) == 8
    assert all(
        set(methods) == {"get"}
        for methods in paths.values()
    )


def test_statistics_empty_run():
    result = StatisticsResponse(
        run_id=11,
        total_events=0,
        failed_logins=0,
        successful_logins=0,
        failed_login_rate=None,
        total_alerts=0,
    )

    assert result.failed_login_rate is None


@pytest.mark.parametrize("rate", [-1, 101])
def test_invalid_statistics_rate(sample_statistics, rate):
    sample_statistics["failed_login_rate"] = rate

    with pytest.raises(ValidationError):
        StatisticsResponse(**sample_statistics)
