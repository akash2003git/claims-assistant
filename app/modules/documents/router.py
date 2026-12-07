from typing import Annotated

import psycopg
from fastapi import APIRouter, Depends, Query, status

from app.infra.db import get_conn
from app.modules.documents.models import Document
from app.modules.documents.repo import insert_document, list_documents
from app.modules.documents.schemas import InsertDocument

router = APIRouter(prefix="/documents", tags=["documents"])
DbConn = Annotated[psycopg.Connection, Depends(get_conn)]


@router.post("/", response_model=Document, status_code=status.HTTP_201_CREATED)
def create_document(document: InsertDocument, conn: DbConn) -> Document:
    with conn.transaction():
        return insert_document(
            conn=conn,
            tenant_id=document.tenant_id,
            title=document.title,
            content=document.content,
            status=document.status,
            document_type=document.document_type,
            metadata=document.metadata,
        )


@router.get("/", response_model=list[Document], status_code=status.HTTP_200_OK)
def get_documents(
    tenant_id: str,
    conn: DbConn,
    limit: int = Query(default=10, ge=1, le=20),
    offset: int = Query(default=0, ge=0),
) -> list[Document]:
    return list_documents(conn=conn, tenant_id=tenant_id, limit=limit, offset=offset)


documents_router = router
