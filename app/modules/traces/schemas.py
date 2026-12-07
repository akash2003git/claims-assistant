from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints

from app.modules.traces.models import TraceStatus


class InsertTrace(BaseModel):
    operation: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    status: TraceStatus
    latency_ms: int = Field(ge=0)
    error_message: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
