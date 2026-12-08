from unittest.mock import Mock

import psycopg
import pytest
from fastapi.testclient import TestClient

from src.logsentinel.api import dependencies
from src.logsentinel.api.main import app
from src.logsentinel.database import DatabaseConfig


@pytest.fixture
def api_environment(monkeypatch):
    variables = {
        "DB_HOST": "127.0.0.1",
        "DB_PORT": "5432",
        "DB_NAME": "logsentinel_test",
        "DB_USER": "logsentinel_api",
        "DB_PASSWORD": "test_only",
        "DB_CONNECT_TIMEOUT": "5",
    }

    for name, value in variables.items():
        monkeypatch.setenv(name, value)


def test_missing_database_configuration(
    api_environment, monkeypatch
):
    monkeypatch.delenv("DB_PASSWORD")

    with TestClient(app) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Database configuration unavailable."
    )


@pytest.mark.parametrize("role", [
    "logsentinel_admin",
    "logsentinel_app",
])
def test_reject_non_api_roles(
    api_environment, monkeypatch, role
):
    monkeypatch.setenv("DB_USER", role)

    connect = Mock()
    monkeypatch.setattr(
        dependencies, "connect_database", connect
    )

    with TestClient(app) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    connect.assert_not_called()


def test_database_unavailable(
    api_environment, monkeypatch
):
    monkeypatch.setattr(
        dependencies,
        "connect_database",
        Mock(side_effect=psycopg.OperationalError(
            "Internal database connection failure"
        )),
    )

    with TestClient(app) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Database service unavailable."
    )

    assert "Internal database" not in response.text


def test_liveness_without_database(monkeypatch):
    monkeypatch.delenv("DB_PASSWORD", raising=False)

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200


def test_read_only_connection(
    api_environment, monkeypatch
):
    connection = Mock()
    context = Mock()

    context.__enter__ = Mock(return_value=connection)
    context.__exit__ = Mock(return_value=False)

    connect = Mock(return_value=context)

    monkeypatch.setattr(
        dependencies, "connect_database", connect
    )

    generator = dependencies.get_database()

    try:
        result = next(generator)

        assert result is connection
        assert connection.read_only is True

        config = connect.call_args.args[0]

        assert isinstance(config, DatabaseConfig)
        assert config.user == "logsentinel_api"

        with pytest.raises(StopIteration):
            next(generator)
    finally:
        generator.close()

    context.__exit__.assert_called_once()
