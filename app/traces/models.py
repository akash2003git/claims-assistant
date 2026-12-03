from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from pydantic import AwareDatetime, Field
from pydantic.dataclasses import dataclass


class TraceStatus(StrEnum):
    OK = "ok"
    ERROR = "error"


@dataclass
class Trace:
    tenant_id: str
    operation: str
    status: TraceStatus
    latency_ms: int = Field(ge=0)
    error_message: str | None = None
    id: UUID = Field(default_factory=uuid4)
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
