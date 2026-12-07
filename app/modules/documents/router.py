from typing import Annotated

import psycopg
from fastapi import APIRouter, Depends, status

from app.infra.db import get_conn
from app.modules.documents.models import Document
from app.modules.documents.repo import insert_document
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


documents_router = router
