from typing import Any

import psycopg
from psycopg.rows import class_row
from psycopg.types.json import Jsonb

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
        INSERT INTO DOCUMENTS (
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
        cur.execute(query, params)
        row = cur.fetchone()
        assert row is not None
        return row
