from typing import Any
from uuid import UUID

import psycopg
from psycopg.rows import class_row
from psycopg.types.json import Jsonb

from app.core.errors import ConflictError
from app.modules.documents.models import Document, DocumentStatus, DocumentType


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


def get_document(conn: psycopg.Connection, id: UUID, tenant_id: str) -> Document | None:
    query = """
        SELECT
            id, tenant_id, title, content,
            status, document_type, metadata,
            is_deleted, created_at, updated_at
        FROM documents
        WHERE tenant_id = %(tenant_id)s AND id = %(id)s AND is_deleted = FALSE
    """
    with conn.cursor(row_factory=class_row(Document)) as cur:
        cur.execute(query, {"tenant_id": tenant_id, "id": id})
        return cur.fetchone()
