from typing import Any

import psycopg
from psycopg.rows import dict_row


def check_database(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute("SELECT 1")
        cur.fetchone()


def list_runs(
    conn: psycopg.Connection,
    limit: int,
    offset: int,
) -> dict[str, Any]:

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute("SELECT COUNT(*) AS total FROM runs")
        total = cur.fetchone()["total"]

        cur.execute(
            """
            SELECT run_id, executed_at, status,
                   duration_seconds
            FROM runs
            ORDER BY run_id DESC
            LIMIT %s OFFSET %s
            """,
            (limit, offset),
        )

        return {
            "items": cur.fetchall(),
            "limit": limit,
            "offset": offset,
            "total": total,
        }


def get_run(
    conn: psycopg.Connection,
    run_id: int,
) -> dict[str, Any] | None:

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT run_id, executed_at, status,
                   duration_seconds
            FROM runs
            WHERE run_id = %s
            """,
            (run_id,),
        )

        return cur.fetchone()


def list_events(
    conn: psycopg.Connection,
    limit: int,
    offset: int,
    run_id: int | None = None,
    success: bool | None = None,
    source_ip: str | None = None,
    username: str | None = None,
) -> dict[str, Any]:

    filters = (run_id, success, source_ip, username)

    params = (
        run_id, run_id,
        success, success,
        source_ip, source_ip,
        username, username,
    )

    with conn.cursor(row_factory=dict_row) as cur:

        cur.execute(
            """
            SELECT COUNT(*) AS total
            FROM events
            WHERE (%s::bigint IS NULL OR run_id = %s)
              AND (%s::boolean IS NULL OR success = %s)
              AND (%s::inet IS NULL OR source_ip = %s)
              AND (%s::text IS NULL OR username = %s)
            """,
            params,
        )

        total = cur.fetchone()["total"]

        cur.execute(
            """
            SELECT event_id, run_id, timestamp,
                   username, host(source_ip) AS source_ip,
                   success
            FROM events
            WHERE (%s::bigint IS NULL OR run_id = %s)
              AND (%s::boolean IS NULL OR success = %s)
              AND (%s::inet IS NULL OR source_ip = %s)
              AND (%s::text IS NULL OR username = %s)
            ORDER BY event_id DESC
            LIMIT %s OFFSET %s
            """,
            (*params, limit, offset),
        )

        return {
            "items": cur.fetchall(),
            "limit": limit,
            "offset": offset,
            "total": total,
        }


def list_alerts(
    conn: psycopg.Connection,
    limit: int,
    offset: int,
    run_id: int | None = None,
    rule_id: str | None = None,
    source_ip: str | None = None,
) -> dict[str, Any]:

    params = (
        run_id, run_id,
        rule_id, rule_id,
        source_ip, source_ip,
    )

    with conn.cursor(row_factory=dict_row) as cur:

        cur.execute(
            """
            SELECT COUNT(*) AS total
            FROM alerts
            WHERE (%s::bigint IS NULL OR run_id = %s)
              AND (%s::text IS NULL OR rule_id = %s)
              AND (%s::inet IS NULL OR source_ip = %s)
            """,
            params,
        )

        total = cur.fetchone()["total"]

        cur.execute(
            """
            SELECT a.alert_id, a.run_id, a.rule_id,
                   host(a.source_ip) AS source_ip,
                   a.failed_attempts,
                   ARRAY(
                       SELECT au.username
                       FROM alert_users au
                       WHERE au.alert_id = a.alert_id
                       ORDER BY au.username
                   ) AS targeted_users
            FROM alerts a
            WHERE (%s::bigint IS NULL OR a.run_id = %s)
              AND (%s::text IS NULL OR a.rule_id = %s)
              AND (%s::inet IS NULL OR a.source_ip = %s)
            ORDER BY a.alert_id DESC
            LIMIT %s OFFSET %s
            """,
            (*params, limit, offset),
        )

        return {
            "items": cur.fetchall(),
            "limit": limit,
            "offset": offset,
            "total": total,
        }


def get_alert(
    conn: psycopg.Connection,
    alert_id: int,
) -> dict[str, Any] | None:

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT a.alert_id, a.run_id, a.rule_id,
                   host(a.source_ip) AS source_ip,
                   a.failed_attempts,
                   ARRAY(
                       SELECT au.username
                       FROM alert_users au
                       WHERE au.alert_id = a.alert_id
                       ORDER BY au.username
                   ) AS targeted_users
            FROM alerts a
            WHERE a.alert_id = %s
            """,
            (alert_id,),
        )

        return cur.fetchone()


def get_statistics(
    conn: psycopg.Connection,
    run_id: int,
) -> dict[str, Any] | None:

    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT
                r.run_id,
                COUNT(e.event_id) AS total_events,

                COUNT(e.event_id)
                    FILTER (WHERE NOT e.success)
                    AS failed_logins,

                COUNT(e.event_id)
                    FILTER (WHERE e.success)
                    AS successful_logins,

                ROUND(
                    100.0 * COUNT(e.event_id)
                    FILTER (WHERE NOT e.success)
                    / NULLIF(COUNT(e.event_id), 0),
                    2
                ) AS failed_login_rate,

                (
                    SELECT COUNT(*)
                    FROM alerts a
                    WHERE a.run_id = r.run_id
                ) AS total_alerts

            FROM runs r
            LEFT JOIN events e
                ON e.run_id = r.run_id
            WHERE r.run_id = %s
            GROUP BY r.run_id
            """,
            (run_id,),
        )

        return cur.fetchone()
