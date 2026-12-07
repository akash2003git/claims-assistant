import time
from collections.abc import Callable
from typing import TypeVar
from uuid import UUID

import psycopg

from app.core.errors import NotFoundError
from app.modules.documents import repo
from app.modules.documents.models import Document
from app.modules.documents.schemas import InsertDocument, UpdateDocument
from app.modules.traces.models import TraceStatus
from app.modules.traces.repo import insert_trace

T = TypeVar("T")


def _run_traced(
    conn: psycopg.Connection,
    tenant_id: str,
    operation: str,
    fn: Callable[[], T],
) -> T:
    """Execute a document operation in its own transaction and always log a trace."""
    start = time.perf_counter()
    trace_status = TraceStatus.OK
    error_message: str | None = None
    try:
        with conn.transaction():
            return fn()
    except Exception as exc:
        trace_status = TraceStatus.ERROR
        error_message = str(exc)
        raise
    finally:
        latency_ms = int((time.perf_counter() - start) * 1000)
        with conn.transaction():
            insert_trace(
                conn=conn,
                tenant_id=tenant_id,
                operation=operation,
                status=trace_status,
                latency_ms=latency_ms,
                error_message=error_message,
            )


def create_document(
    conn: psycopg.Connection,
    tenant_id: str,
    payload: InsertDocument,
) -> Document:
    return _run_traced(
        conn=conn,
        tenant_id=tenant_id,
        operation="documents.create",
        fn=lambda: repo.insert_document(
            conn=conn,
            tenant_id=tenant_id,
            title=payload.title,
            content=payload.content,
            status=payload.status,
            document_type=payload.document_type,
            metadata=payload.metadata,
        ),
    )


def list_documents(
    conn: psycopg.Connection,
    tenant_id: str,
    limit: int = 10,
    offset: int = 0,
) -> list[Document]:
    return _run_traced(
        conn=conn,
        tenant_id=tenant_id,
        operation="documents.list",
        fn=lambda: repo.list_documents(
            conn=conn,
            tenant_id=tenant_id,
            limit=limit,
            offset=offset,
        ),
    )


def get_document(conn: psycopg.Connection, tenant_id: str, doc_id: UUID) -> Document:
    def _fetch() -> Document:
        doc = repo.get_document(conn=conn, tenant_id=tenant_id, doc_id=doc_id)
        if doc is None:
            raise NotFoundError(f"Document '{doc_id}' not found")
        return doc

    return _run_traced(
        conn=conn,
        tenant_id=tenant_id,
        operation="documents.get",
        fn=_fetch,
    )


def update_document(
    conn: psycopg.Connection, tenant_id: str, doc_id: UUID, payload: UpdateDocument
) -> Document:
    updates = payload.model_dump(exclude_unset=True)

    def _update() -> Document:
        if not updates:
            doc = repo.get_document(conn=conn, doc_id=doc_id, tenant_id=tenant_id)
        else:
            doc = repo.update_document(
                conn=conn, doc_id=doc_id, tenant_id=tenant_id, updates=updates
            )
        if doc is None:
            raise NotFoundError(f"Document '{doc_id}' not found")
        return doc

    return _run_traced(
        conn=conn,
        tenant_id=tenant_id,
        operation="documents.update",
        fn=_update,
    )


def delete_document(conn: psycopg.Connection, tenant_id: str, doc_id: UUID) -> None:
    def _delete() -> None:
        deleted = repo.delete_document(conn=conn, doc_id=doc_id, tenant_id=tenant_id)
        if not deleted:
            raise NotFoundError(f"Document '{doc_id}' not found")

    _run_traced(
        conn=conn,
        tenant_id=tenant_id,
        operation="documents.delete",
        fn=_delete,
    )
