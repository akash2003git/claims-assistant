from typing import Annotated

import psycopg
from fastapi import APIRouter, Depends, Query, status

from app.core.tenancy import TenantId
from app.infra.db import get_conn
from app.modules.documents import service
from app.modules.documents.models import Document
from app.modules.documents.schemas import InsertDocument

router = APIRouter(prefix="/documents", tags=["documents"])
DbConn = Annotated[psycopg.Connection, Depends(get_conn)]


@router.post("", response_model=Document, status_code=status.HTTP_201_CREATED)
def create_document(
    document: InsertDocument,
    tenant_id: TenantId,
    conn: DbConn,
) -> Document:
    return service.create_document(conn=conn, tenant_id=tenant_id, payload=document)


@router.get("", response_model=list[Document], status_code=status.HTTP_200_OK)
def get_documents(
    tenant_id: TenantId,
    conn: DbConn,
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Document]:
    return service.list_documents(
        conn=conn, tenant_id=tenant_id, limit=limit, offset=offset
    )


documents_router = router
