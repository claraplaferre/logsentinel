from datetime import datetime
from unittest.mock import patch, MagicMock

import pytest
import psycopg

from src.logsentinel.database import (
    DatabaseConfig,
    DatabaseConfigurationError,
    connect_database,
    persist_run,
)
from src.logsentinel.models import (
    SecurityEvent,
    SecurityAlert,
)


@pytest.fixture
def database_env(monkeypatch):
    values = {
        "DB_HOST": "127.0.0.1",
        "DB_PORT": "5432",
        "DB_NAME": "logsentinel",
        "DB_USER": "logsentinel_app",
        "DB_PASSWORD": "test_password",
        "DB_CONNECT_TIMEOUT": "5",
    }

    for name, value in values.items():
        monkeypatch.setenv(name, value)

    return values


@pytest.fixture
def config(database_env):
    return DatabaseConfig.from_env()


# Configuration tests

def test_database_config_from_env(database_env):
    config = DatabaseConfig.from_env()

    assert config.host == "127.0.0.1"
    assert config.port == 5432
    assert config.dbname == "logsentinel"
    assert config.user == "logsentinel_app"
    assert config.password == "test_password"
    assert config.connect_timeout == 5


def test_database_password_hidden(config):
    assert config.password not in repr(config)


@pytest.mark.parametrize(
    "variable",
    [
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    ],
)
def test_missing_database_variable(
    database_env, monkeypatch, variable
):
    monkeypatch.delenv(variable)

    with pytest.raises(DatabaseConfigurationError):
        DatabaseConfig.from_env()


@pytest.mark.parametrize(
    "port",
    ["0", "-1", "65536", "invalid"],
)
def test_invalid_database_port(
    database_env, monkeypatch, port
):
    monkeypatch.setenv("DB_PORT", port)

    with pytest.raises(DatabaseConfigurationError):
        DatabaseConfig.from_env()


@pytest.mark.parametrize(
    "timeout",
    ["0", "-1", "invalid"],
)
def test_invalid_connection_timeout(
    database_env, monkeypatch, timeout
):
    monkeypatch.setenv("DB_CONNECT_TIMEOUT", timeout)

    with pytest.raises(DatabaseConfigurationError):
        DatabaseConfig.from_env()


def test_default_connection_timeout(
    database_env, monkeypatch
):
    monkeypatch.delenv("DB_CONNECT_TIMEOUT")

    assert DatabaseConfig.from_env().connect_timeout == 5


# Connection management tests

@patch("src.logsentinel.database.psycopg.connect")
def test_connect_database(mock_connect, config):
    connection = connect_database(config)

    mock_connect.assert_called_once_with(
        host=config.host,
        port=config.port,
        dbname=config.dbname,
        user=config.user,
        password=config.password,
        connect_timeout=config.connect_timeout,
    )

    assert connection is mock_connect.return_value


@patch("src.logsentinel.database.psycopg.connect")
def test_database_connection_failure(mock_connect, config):
    mock_connect.side_effect = psycopg.OperationalError(
        "Connection failed"
    )

    with pytest.raises(psycopg.OperationalError):
        connect_database(config)


# Persistence tests

@patch("src.logsentinel.database.connect_database")
def test_persist_run(mock_connect, config):
    connection = MagicMock()
    cursor = MagicMock()

    mock_connect.return_value.__enter__.return_value = (
        connection
    )
    connection.cursor.return_value.__enter__.return_value = (
        cursor
    )

    cursor.fetchone.side_effect = [(1,), (2,)]

    event = SecurityEvent(
        timestamp=datetime(2026, 12, 7, 10, 0),
        username="alice",
        source_ip="192.0.2.10",
        success=False,
    )

    alert = SecurityAlert(
        rule_id="LS-001",
        source_ip="192.0.2.10",
        failed_attempts=3,
        targeted_users={"alice", "bob"},
    )

    run_id = persist_run(
        config, [event], [alert], 0.1
    )

    assert run_id == 1

    assert cursor.execute.call_count == 2
    assert cursor.executemany.call_count == 2

    run_insert, alert_insert = cursor.execute.call_args_list

    assert "INSERT INTO runs" in run_insert.args[0]
    assert run_insert.args[1] == ("success", 0.1)

    assert "INSERT INTO alerts" in alert_insert.args[0]
    assert alert_insert.args[1] == (
        1, "LS-001", "192.0.2.10", 3
    )

    event_insert, user_insert = (
        cursor.executemany.call_args_list
    )

    assert "INSERT INTO events" in event_insert.args[0]
    assert event_insert.args[1] == [
        (
            1,
            event.timestamp,
            "alice",
            "192.0.2.10",
            False,
        )
    ]

    assert "INSERT INTO alert_users" in user_insert.args[0]
    assert user_insert.args[1] == [
        (2, "alice"),
        (2, "bob"),
    ]

    mock_connect.return_value.__exit__.assert_called_once_with(
        None, None, None
    )


@patch("src.logsentinel.database.connect_database")
def test_persist_empty_run(mock_connect, config):
    connection = mock_connect.return_value.__enter__.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    cursor.fetchone.return_value = (1,)

    assert persist_run(config, [], [], 0.1) == 1

    assert cursor.execute.call_count == 1


@patch("src.logsentinel.database.connect_database")
def test_persistence_error_propagates(mock_connect, config):
    connection = mock_connect.return_value.__enter__.return_value
    cursor = connection.cursor.return_value.__enter__.return_value

    cursor.execute.side_effect = psycopg.IntegrityError(
        "Constraint violation"
    )

    with pytest.raises(psycopg.IntegrityError):
        persist_run(config, [], [], 0.1)

    exit_args = mock_connect.return_value.__exit__.call_args.args

    assert exit_args[0] is psycopg.IntegrityError

# CLI integration tests

@pytest.mark.parametrize(
    "variable,value",
    [
        ("DB_PASSWORD", ""),
        ("DB_PORT", "99999"),
    ],
)
def test_cli_invalid_database_configuration(
    database_env, monkeypatch, capsys, variable, value
):
    from src.logsentinel.main import main

    monkeypatch.setenv(variable, value)
    monkeypatch.setattr(
        "sys.argv",
        ["logsentinel", "--year", "2026", "--database"],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    assert "Database configuration error" in capsys.readouterr().err


@patch("src.logsentinel.main.persist_run")
def test_cli_database_failure(
    mock_persist, database_env, monkeypatch, capsys
):
    from src.logsentinel.main import main

    mock_persist.side_effect = psycopg.OperationalError(
        "Connection failed"
    )

    monkeypatch.setattr(
        "sys.argv",
        ["logsentinel", "--year", "2026", "--database"],
    )

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 1
    assert "Database persistence failed" in capsys.readouterr().err


@patch("src.logsentinel.main.persist_run")
def test_cli_database_success(
    mock_persist, database_env, monkeypatch, capsys
):
    from src.logsentinel.main import main

    mock_persist.return_value = 123

    monkeypatch.setattr(
        "sys.argv",
        ["logsentinel", "--year", "2026", "--database"],
    )

    main()

    mock_persist.assert_called_once()

    assert "run_id=123" in capsys.readouterr().out


@patch("src.logsentinel.main.persist_run")
def test_cli_database_disabled(
    mock_persist, monkeypatch
):
    from src.logsentinel.main import main

    monkeypatch.setattr(
        "sys.argv",
        ["logsentinel", "--year", "2026"],
    )

    main()

    mock_persist.assert_not_called()
