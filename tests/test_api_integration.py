import os

import psycopg
import pytest
from fastapi.testclient import TestClient

from src.logsentinel.api.main import app
from src.logsentinel.database import (
    DatabaseConfig,
    connect_database,
)


pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_API_INTEGRATION") != "1",
    reason="API integration tests are disabled.",
)


@pytest.fixture
def database_config():
    config = DatabaseConfig.from_env()

    if config.dbname != "logsentinel_test":
        pytest.fail(
            "Integration tests require logsentinel_test."
        )

    if config.user != "logsentinel_api":
        pytest.fail(
            "Integration tests require logsentinel_api."
        )

    return config


@pytest.fixture
def client(database_config):
    with TestClient(app) as test_client:
        yield test_client


def test_database_readiness(client):
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


@pytest.mark.parametrize("endpoint", [
    "/api/v1/runs",
    "/api/v1/events",
    "/api/v1/alerts",
])
def test_database_collection(client, endpoint):
    response = client.get(endpoint)

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["items"], list)
    assert data["limit"] == 50
    assert data["offset"] == 0
    assert data["total"] >= len(data["items"])


def test_database_pagination(client):
    response = client.get(
        "/api/v1/events",
        params={"limit": 1, "offset": 0},
    )

    assert response.status_code == 200
    assert len(response.json()["items"]) <= 1


def test_database_ip_filters(client):
    for address in ("203.0.113.42", "2001:db8::1"):
        response = client.get(
            "/api/v1/events",
            params={"source_ip": address},
        )

        assert response.status_code == 200

        for event in response.json()["items"]:
            assert event["source_ip"] == address


def test_parameterized_username_filter(client):
    payload = "test' OR '1'='1"

    response = client.get(
        "/api/v1/events",
        params={"username": payload},
    )

    assert response.status_code == 200

    for event in response.json()["items"]:
        assert event["username"] == payload


def test_api_role_cannot_insert(database_config):
    with pytest.raises(
        psycopg.errors.InsufficientPrivilege
    ):
        with connect_database(database_config) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO runs (
                        status, duration_seconds
                    )
                    VALUES ('success', 0)
                """)


def test_api_role_cannot_delete(database_config):
    with pytest.raises(
        psycopg.errors.InsufficientPrivilege
    ):
        with connect_database(database_config) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM runs WHERE FALSE"
                )

@pytest.fixture
def seeded_run_id(client):
    response = client.get(
        "/api/v1/events",
        params={"username": "api_test_admin", "limit": 1},
    )

    assert response.status_code == 200

    items = response.json()["items"]

    assert items, "Controlled API test data is missing."

    return items[0]["run_id"]


def test_seeded_run_details(client, seeded_run_id):
    response = client.get(f"/api/v1/runs/{seeded_run_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["run_id"] == seeded_run_id
    assert data["status"] == "success"
    assert data["duration_seconds"] == 0.125


def test_seeded_statistics(client, seeded_run_id):
    response = client.get(
        "/api/v1/statistics",
        params={"run_id": seeded_run_id},
    )

    assert response.status_code == 200

    assert response.json() == {
        "run_id": seeded_run_id,
        "total_events": 4,
        "failed_logins": 3,
        "successful_logins": 1,
        "failed_login_rate": 75.0,
        "total_alerts": 1,
    }


def test_seeded_failed_events(client, seeded_run_id):
    response = client.get(
        "/api/v1/events",
        params={
            "run_id": seeded_run_id,
            "success": False,
            "source_ip": "203.0.113.42",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert len(data["items"]) == 3

    assert {event["username"] for event in data["items"]} == {
        "api_test_admin",
        "api_test_root",
        "api_test_guest",
    }

    assert all(
        event["success"] is False
        for event in data["items"]
    )


def test_seeded_ipv6_event(client, seeded_run_id):
    response = client.get(
        "/api/v1/events",
        params={
            "run_id": seeded_run_id,
            "source_ip": "2001:db8::1",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["username"] == "api_test_ipv6"
    assert data["items"][0]["source_ip"] == "2001:db8::1"
    assert data["items"][0]["success"] is True


def test_seeded_pagination(client, seeded_run_id):
    first = client.get(
        "/api/v1/events",
        params={
            "run_id": seeded_run_id,
            "limit": 2,
            "offset": 0,
        },
    )

    second = client.get(
        "/api/v1/events",
        params={
            "run_id": seeded_run_id,
            "limit": 2,
            "offset": 2,
        },
    )

    assert first.status_code == 200
    assert second.status_code == 200

    page_one = first.json()
    page_two = second.json()

    assert page_one["total"] == 4
    assert page_two["total"] == 4

    assert len(page_one["items"]) == 2
    assert len(page_two["items"]) == 2

    first_ids = {
        event["event_id"] for event in page_one["items"]
    }

    second_ids = {
        event["event_id"] for event in page_two["items"]
    }

    assert first_ids.isdisjoint(second_ids)
    assert len(first_ids | second_ids) == 4


def test_seeded_alert_details(client, seeded_run_id):
    response = client.get(
        "/api/v1/alerts",
        params={
            "run_id": seeded_run_id,
            "rule_id": "LS-001",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1

    alert = data["items"][0]

    assert alert["failed_attempts"] == 3
    assert alert["source_ip"] == "203.0.113.42"

    assert set(alert["targeted_users"]) == {
        "api_test_admin",
        "api_test_root",
        "api_test_guest",
    }

    detail = client.get(
        f"/api/v1/alerts/{alert['alert_id']}"
    )

    assert detail.status_code == 200
    assert detail.json() == alert


def test_seeded_sql_injection_filter(client, seeded_run_id):
    response = client.get(
        "/api/v1/events",
        params={
            "run_id": seeded_run_id,
            "username": "test' OR '1'='1",
        },
    )

    assert response.status_code == 200
    assert response.json()["total"] == 0
    assert response.json()["items"] == []
