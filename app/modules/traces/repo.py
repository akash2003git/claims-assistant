from typing import Any

import psycopg
from psycopg.rows import class_row
from psycopg.types.json import Jsonb

from app.modules.traces.models import Trace, TraceStatus


def insert_trace(
    conn: psycopg.Connection,
    tenant_id: str,
    operation: str,
    status: TraceStatus,
    latency_ms: int,
    error_message: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> Trace:
    query = """
        INSERT INTO traces (
            tenant_id, operation, status,
            latency_ms, error_message, metadata
        )
        VALUES (
            %(tenant_id)s, %(operation)s, %(status)s,
            %(latency_ms)s, %(error_message)s, %(metadata)s
        )
        RETURNING
            id, tenant_id, operation, status,
            latency_ms, error_message, metadata, created_at;
    """
    params = {
        "tenant_id": tenant_id,
        "operation": operation,
        "status": status,
        "latency_ms": latency_ms,
        "error_message": error_message,
        "metadata": Jsonb(metadata or {}),
    }

    with conn.cursor(row_factory=class_row(Trace)) as cur:
        cur.execute(query, params)
        row = cur.fetchone()
        assert row is not None
        return row


def list_traces(
    conn: psycopg.Connection,
    tenant_id: str,
    limit: int = 100,
) -> list[Trace]:
    query = """
        SELECT
            id, tenant_id, operation, status,
            latency_ms, error_message, metadata, created_at
        FROM traces
        WHERE tenant_id = %(tenant_id)s
        ORDER BY created_at DESC
        LIMIT %(limit)s;
    """
    with conn.cursor(row_factory=class_row(Trace)) as cur:
        cur.execute(query, {"tenant_id": tenant_id, "limit": limit})
        return cur.fetchall()
