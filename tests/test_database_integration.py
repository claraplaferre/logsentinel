import os
from datetime import datetime

import psycopg
import pytest

from src.logsentinel.database import (
    DatabaseConfig,
    connect_database,
    persist_run,
)
from src.logsentinel.models import (
    SecurityEvent,
    SecurityAlert,
)


pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_DB_INTEGRATION") != "1",
    reason="PostgreSQL integration tests are disabled",
)


@pytest.fixture
def config():
    config = DatabaseConfig.from_env()

    if config.dbname != "logsentinel_test":
        pytest.fail(
            "Integration tests require logsentinel_test."
        )

    return config

@pytest.fixture
def event():
    return SecurityEvent(
        timestamp=datetime(2026, 12, 7, 10, 0),
        username="integration_test",
        source_ip="192.0.2.100",
        success=False,
    )


@pytest.fixture
def alert():
    return SecurityAlert(
        rule_id="LS-001",
        source_ip="192.0.2.100",
        failed_attempts=3,
        targeted_users={"alice", "bob", "charlie"},
    )


def get_counts(config):
    with connect_database(config) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    (SELECT COUNT(*) FROM runs),
                    (SELECT COUNT(*) FROM events),
                    (SELECT COUNT(*) FROM alerts),
                    (SELECT COUNT(*) FROM alert_users)
            """)
            return cur.fetchone()


def test_postgresql_connection(config):
    with connect_database(config) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user")
            assert cur.fetchone()[0] == config.user

    assert conn.closed


def test_postgresql_persistence(config, event, alert):
    run_id = persist_run(
        config, [event], [alert], 0.1
    )

    with connect_database(config) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT status, duration_seconds
                FROM runs
                WHERE run_id = %s
                """,
                (run_id,),
            )

            assert cur.fetchone() == ("success", 0.1)

            cur.execute(
                """
                SELECT username, host(source_ip), success
                FROM events
                WHERE run_id = %s
                """,
                (run_id,),
            )

            assert cur.fetchall() == [
                ("integration_test", "192.0.2.100", False)
            ]

            cur.execute(
                """
                SELECT
                    a.rule_id,
                    a.failed_attempts,
                    array_agg(u.username ORDER BY u.username)
                FROM alerts a
                JOIN alert_users u
                    ON a.alert_id = u.alert_id
                WHERE a.run_id = %s
                GROUP BY a.alert_id
                """,
                (run_id,),
            )

            assert cur.fetchone() == (
                "LS-001",
                3,
                ["alice", "bob", "charlie"],
            )


def test_postgresql_atomic_rollback(config, event, alert):
    before = get_counts(config)

    alert.failed_attempts = 0

    with pytest.raises(psycopg.errors.CheckViolation):
        persist_run(config, [event], [alert], 0.1)

    assert get_counts(config) == before


def test_postgresql_parameterized_query(config):
    payload = "test'; DROP TABLE events; --"

    with connect_database(config) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT %s::text", (payload,))
            assert cur.fetchone()[0] == payload


def test_postgresql_least_privilege(config):
    with pytest.raises(psycopg.errors.InsufficientPrivilege):
        with connect_database(config) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM runs WHERE FALSE"
                )
