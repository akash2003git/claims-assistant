from typing import Annotated

import psycopg
from fastapi import APIRouter, Depends, Query, status

from app.core.tenancy import TenantId
from app.infra.db import get_conn
from app.modules.traces.models import Trace
from app.modules.traces.repo import insert_trace, list_traces
from app.modules.traces.schemas import InsertTrace

router = APIRouter(prefix="/traces", tags=["traces"])
DbConn = Annotated[psycopg.Connection, Depends(get_conn)]


@router.post(
    "",
    response_model=Trace,
    status_code=status.HTTP_201_CREATED,
)
def create_trace(
    trace: InsertTrace,
    tenant_id: TenantId,
    conn: DbConn,
) -> Trace:
    with conn.transaction():
        return insert_trace(
            conn=conn,
            tenant_id=tenant_id,
            operation=trace.operation,
            status=trace.status,
            latency_ms=trace.latency_ms,
            error_message=trace.error_message,
            metadata=trace.metadata,
        )


@router.get("", status_code=status.HTTP_200_OK)
def get_traces(
    tenant_id: TenantId,
    conn: DbConn,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[Trace]:
    return list_traces(conn=conn, tenant_id=tenant_id, limit=limit)


traces_router = router
