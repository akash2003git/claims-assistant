from typing import Any

from pydantic import BaseModel, Field

from app.modules.traces.models import TraceStatus


class InsertTrace(BaseModel):
    operation: str
    status: TraceStatus
    latency_ms: int = Field(ge=0)
    error_message: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
