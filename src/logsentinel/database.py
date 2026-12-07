import os
from dataclasses import dataclass, field

import psycopg
from .models import SecurityEvent, SecurityAlert

class DatabaseConfigurationError(ValueError):
    """Raised when database configuration is invalid."""


@dataclass(frozen=True)
class DatabaseConfig:
    """PostgreSQL connection configuration."""

    host: str
    port: int
    dbname: str
    user: str
    password: str = field(repr=False)
    connect_timeout: int = 5

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Load and validate database environment variables."""

        required = (
            "DB_HOST",
            "DB_PORT",
            "DB_NAME",
            "DB_USER",
            "DB_PASSWORD",
        )

        missing = [
            name for name in required
            if not os.environ.get(name, "").strip()
        ]

        if missing:
            raise DatabaseConfigurationError(
                "Missing database configuration: "
                + ", ".join(missing)
            )

        try:
            port = int(os.environ["DB_PORT"])
            connect_timeout = int(
                os.environ.get("DB_CONNECT_TIMEOUT", "5")
            )
        except ValueError:
            raise DatabaseConfigurationError(
                "Database port and timeout must be integers."
            ) from None

        if not 1 <= port <= 65535:
            raise DatabaseConfigurationError(
                "DB_PORT must be between 1 and 65535."
            )

        if connect_timeout < 1:
            raise DatabaseConfigurationError(
                "DB_CONNECT_TIMEOUT must be positive."
            )

        return cls(
            host=os.environ["DB_HOST"],
            port=port,
            dbname=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            connect_timeout=connect_timeout,
        )


def connect_database(
    config: DatabaseConfig,
) -> psycopg.Connection:
    """Open a PostgreSQL connection."""

    return psycopg.connect(
        host=config.host,
        port=config.port,
        dbname=config.dbname,
        user=config.user,
        password=config.password,
        connect_timeout=config.connect_timeout,
    )

def persist_run(
    config: DatabaseConfig,
    events: list[SecurityEvent],
    alerts: list[SecurityAlert],
    duration_seconds: float,
) -> int:
    """Persist a successful execution in a single transaction."""

    with connect_database(config) as conn:
        with conn.cursor() as cur:

            # Insert execution record
            cur.execute(
                """
                INSERT INTO runs (status, duration_seconds)
                VALUES (%s, %s)
                RETURNING run_id
                """,
                ("success", duration_seconds),
            )

            run_id = cur.fetchone()[0]

            # Insert security events
            cur.executemany(
                """
                INSERT INTO events (
                    run_id,
                    timestamp,
                    username,
                    source_ip,
                    success
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                [
                    (
                        run_id,
                        event.timestamp,
                        event.username,
                        event.source_ip,
                        event.success,
                    )
                    for event in events
                ],
            )

            # Insert security alerts
            for alert in alerts:
                cur.execute(
                    """
                    INSERT INTO alerts (
                        run_id,
                        rule_id,
                        source_ip,
                        failed_attempts
                    )
                    VALUES (%s, %s, %s, %s)
                    RETURNING alert_id
                    """,
                    (
                        run_id,
                        alert.rule_id,
                        alert.source_ip,
                        alert.failed_attempts,
                    ),
                )

                alert_id = cur.fetchone()[0]

                # Insert targeted users
                cur.executemany(
                    """
                    INSERT INTO alert_users (
                        alert_id,
                        username
                    )
                    VALUES (%s, %s)
                    """,
                    [
                        (alert_id, username)
                        for username in sorted(
                            alert.targeted_users
                        )
                    ],
                )

    return run_id
