from typing import Any
from uuid import UUID

import psycopg
from psycopg import sql
from psycopg.rows import class_row
from psycopg.types.json import Jsonb

from app.core.errors import ConflictError
from app.modules.documents.models import Document, DocumentStatus, DocumentType

ALLOWED_UPDATE_FIELDS = frozenset(
    {"title", "content", "status", "document_type", "metadata"}
)


def insert_document(
    conn: psycopg.Connection,
    tenant_id: str,
    title: str,
    content: str,
    status: DocumentStatus,
    document_type: DocumentType,
    metadata: dict[str, Any] | None = None,
) -> Document:
    query = """
        INSERT INTO documents (
            tenant_id, title, content,
            status, document_type, metadata
        )
        VALUES (
            %(tenant_id)s, %(title)s, %(content)s,
            %(status)s, %(document_type)s, %(metadata)s
        )
        RETURNING
            id, tenant_id, title, content,
            status, document_type, metadata,
            is_deleted, created_at, updated_at
    """
    params = {
        "tenant_id": tenant_id,
        "title": title,
        "content": content,
        "status": status,
        "document_type": document_type,
        "metadata": Jsonb(metadata or {}),
    }

    with conn.cursor(row_factory=class_row(Document)) as cur:
        try:
            cur.execute(query, params)
        except psycopg.errors.UniqueViolation as exc:
            raise ConflictError(
                f"Document with title '{title}' already exists"
            ) from exc
        row = cur.fetchone()
        assert row is not None
        return row


def list_documents(
    conn: psycopg.Connection, tenant_id: str, limit: int = 10, offset: int = 0
) -> list[Document]:
    query = """
        SELECT
            id, tenant_id, title, content,
            status, document_type, metadata,
            is_deleted, created_at, updated_at
        FROM documents
        WHERE tenant_id = %(tenant_id)s AND is_deleted = FALSE
        ORDER BY created_at DESC
        LIMIT %(limit)s OFFSET %(offset)s;
    """
    with conn.cursor(row_factory=class_row(Document)) as cur:
        cur.execute(query, {"tenant_id": tenant_id, "limit": limit, "offset": offset})
        return cur.fetchall()


def get_document(
    conn: psycopg.Connection, doc_id: UUID, tenant_id: str
) -> Document | None:
    query = """
        SELECT
            id, tenant_id, title, content,
            status, document_type, metadata,
            is_deleted, created_at, updated_at
        FROM documents
        WHERE tenant_id = %(tenant_id)s AND id = %(doc_id)s AND is_deleted = FALSE
    """
    with conn.cursor(row_factory=class_row(Document)) as cur:
        cur.execute(query, {"tenant_id": tenant_id, "doc_id": doc_id})
        return cur.fetchone()


def update_document(
    conn: psycopg.Connection,
    doc_id: UUID,
    tenant_id: str,
    updates: dict[str, Any],
) -> Document | None:

    if not updates:
        raise ValueError("updates cannot be empty")
    unknown = set(updates) - ALLOWED_UPDATE_FIELDS
    if unknown:
        raise ValueError(f"Unsupported update fields: {sorted(unknown)}")

    assignments = sql.SQL(", ").join(
        sql.SQL("{} = {}").format(sql.Identifier(col), sql.Placeholder(col))
        for col in updates
    )

    query = sql.SQL("""
        UPDATE documents
        SET {assignments}, updated_at = CURRENT_TIMESTAMP
        WHERE id = %(doc_id)s AND tenant_id = %(tenant_id)s AND is_deleted = FALSE
        RETURNING
            id, tenant_id, title, content,
            status, document_type, metadata,
            is_deleted, created_at, updated_at
    """).format(assignments=assignments)

    params = dict(updates)
    if "metadata" in params and params["metadata"] is not None:
        params["metadata"] = Jsonb(params["metadata"])
    params["doc_id"] = doc_id
    params["tenant_id"] = tenant_id

    with conn.cursor(row_factory=class_row(Document)) as cur:
        try:
            cur.execute(query, params)
        except psycopg.errors.UniqueViolation as exc:
            raise ConflictError(
                f"Document with title '{updates.get('title')}' already exists"
            ) from exc
        return cur.fetchone()


def delete_document(conn: psycopg.Connection, doc_id: UUID, tenant_id: str) -> bool:
    query = """
        UPDATE documents
        SET is_deleted = TRUE, updated_at = CURRENT_TIMESTAMP
        WHERE id = %(doc_id)s AND tenant_id = %(tenant_id)s AND is_deleted = FALSE
        RETURNING id
    """
    with conn.cursor() as cur:
        cur.execute(query, {"doc_id": doc_id, "tenant_id": tenant_id})
        return cur.fetchone() is not None
