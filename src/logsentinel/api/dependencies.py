from collections.abc import Iterator

import psycopg
from fastapi import HTTPException

from ..database import (
    DatabaseConfig,
    DatabaseConfigurationError,
    connect_database,
)


def get_database() -> Iterator[psycopg.Connection]:
    """Provide a read-only database connection."""

    try:
        config = DatabaseConfig.from_env()

        if config.user != "logsentinel_api":
            raise DatabaseConfigurationError(
                "Invalid API database role."
            )

        with connect_database(config) as conn:
            conn.read_only = True
            yield conn

    except DatabaseConfigurationError:
        raise HTTPException(
            status_code=503,
            detail="Database configuration unavailable.",
        ) from None

    except psycopg.Error:
        raise HTTPException(
            status_code=503,
            detail="Database service unavailable.",
        ) from None
