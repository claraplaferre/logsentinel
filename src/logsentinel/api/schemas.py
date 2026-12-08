from datetime import datetime
from ipaddress import IPv4Address, IPv6Address
from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, Field


T = TypeVar("T")


class HealthResponse(BaseModel):
    status: Literal["ok", "ready"]


class RunResponse(BaseModel):
    run_id: int = Field(gt=0)
    executed_at: datetime
    status: Literal["success", "failed"]
    duration_seconds: float = Field(
        ge=0, allow_inf_nan=False
    )


class EventResponse(BaseModel):
    event_id: int = Field(gt=0)
    run_id: int = Field(gt=0)
    timestamp: datetime
    username: str = Field(min_length=1)
    source_ip: IPv4Address | IPv6Address
    success: bool


class AlertResponse(BaseModel):
    alert_id: int = Field(gt=0)
    run_id: int = Field(gt=0)
    rule_id: str = Field(min_length=1)
    source_ip: IPv4Address | IPv6Address
    failed_attempts: int = Field(gt=0)
    targeted_users: list[str]


class StatisticsResponse(BaseModel):
    run_id: int = Field(gt=0)
    total_events: int = Field(ge=0)
    failed_logins: int = Field(ge=0)
    successful_logins: int = Field(ge=0)
    failed_login_rate: float | None = Field(
        ge=0, le=100
    )
    total_alerts: int = Field(ge=0)


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    limit: int = Field(gt=0, le=100)
    offset: int = Field(ge=0)
    total: int = Field(ge=0)
