from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Path, Query
from pydantic import IPvAnyAddress

from . import repository
from .dependencies import get_database
from .schemas import (
    AlertResponse,
    EventResponse,
    HealthResponse,
    PaginatedResponse,
    RunResponse,
    StatisticsResponse,
)

from .telemetry import configure_telemetry

app = FastAPI(
    title="LogSentinel API",
    description=(
        "Read-only REST API for security event analysis, "
        "alert investigation and execution monitoring."
    ),
    version="1.0.0",
)

Database = Annotated[
    psycopg.Connection,
    Depends(get_database),
]

Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=100000)]
RunFilter = Annotated[int | None, Query(gt=0)]
ResourceID = Annotated[int, Path(gt=0)]
IPFilter = Annotated[IPvAnyAddress | None, Query()]


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
)
def health():
    """Check whether the API process is available."""
    return {"status": "ok"}


@app.get(
    "/ready",
    response_model=HealthResponse,
    tags=["Health"],
)
def readiness(conn: Database):
    """Check database connectivity."""
    repository.check_database(conn)
    return {"status": "ready"}


@app.get(
    "/api/v1/runs",
    response_model=PaginatedResponse[RunResponse],
    tags=["Runs"],
)
def list_runs(
    conn: Database,
    limit: Limit = 50,
    offset: Offset = 0,
):
    return repository.list_runs(conn, limit, offset)


@app.get(
    "/api/v1/runs/{run_id}",
    response_model=RunResponse,
    tags=["Runs"],
)
def get_run(run_id: ResourceID, conn: Database):

    result = repository.get_run(conn, run_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Run not found.",
        )

    return result


@app.get(
    "/api/v1/events",
    response_model=PaginatedResponse[EventResponse],
    tags=["Events"],
)
def list_events(
    conn: Database,
    limit: Limit = 50,
    offset: Offset = 0,
    run_id: RunFilter = None,
    success: bool | None = None,
    source_ip: IPFilter = None,
    username: Annotated[
        str | None, Query(min_length=1, max_length=256)
    ] = None,
):
    return repository.list_events(
        conn=conn,
        limit=limit,
        offset=offset,
        run_id=run_id,
        success=success,
        source_ip=str(source_ip) if source_ip else None,
        username=username,
    )


@app.get(
    "/api/v1/alerts",
    response_model=PaginatedResponse[AlertResponse],
    tags=["Alerts"],
)
def list_alerts(
    conn: Database,
    limit: Limit = 50,
    offset: Offset = 0,
    run_id: RunFilter = None,
    rule_id: Annotated[
        str | None, Query(min_length=1, max_length=64)
    ] = None,
    source_ip: IPFilter = None,
):
    return repository.list_alerts(
        conn=conn,
        limit=limit,
        offset=offset,
        run_id=run_id,
        rule_id=rule_id,
        source_ip=str(source_ip) if source_ip else None,
    )


@app.get(
    "/api/v1/alerts/{alert_id}",
    response_model=AlertResponse,
    tags=["Alerts"],
)
def get_alert(alert_id: ResourceID, conn: Database):

    result = repository.get_alert(conn, alert_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Alert not found.",
        )

    return result


@app.get(
    "/api/v1/statistics",
    response_model=StatisticsResponse,
    tags=["Statistics"],
)
def get_statistics(
    conn: Database,
    run_id: Annotated[int, Query(gt=0)],
):
    result = repository.get_statistics(conn, run_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Run not found.",
        )

    return result

configure_telemetry(app)
