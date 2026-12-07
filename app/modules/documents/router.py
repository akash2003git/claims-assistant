from typing import Annotated
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Query, status

from app.core.tenancy import TenantId
from app.infra.db import get_conn
from app.modules.documents import service
from app.modules.documents.schemas import DocumentResponse, InsertDocument

router = APIRouter(prefix="/documents", tags=["documents"])
DbConn = Annotated[psycopg.Connection, Depends(get_conn)]


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
def create_document(
    document: InsertDocument,
    tenant_id: TenantId,
    conn: DbConn,
) -> DocumentResponse:
    doc = service.create_document(conn=conn, tenant_id=tenant_id, payload=document)
    return DocumentResponse.model_validate(doc)


@router.get("", response_model=list[DocumentResponse], status_code=status.HTTP_200_OK)
def get_documents(
    tenant_id: TenantId,
    conn: DbConn,
    limit: Annotated[int, Query(ge=1, le=20)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[DocumentResponse]:
    docs = service.list_documents(
        conn=conn, tenant_id=tenant_id, limit=limit, offset=offset
    )
    return [DocumentResponse.model_validate(doc) for doc in docs]


@router.get("/{id}", response_model=DocumentResponse, status_code=status.HTTP_200_OK)
def get_document_by_id(conn: DbConn, tenant_id: TenantId, id: UUID) -> DocumentResponse:
    doc = service.get_document(conn=conn, tenant_id=tenant_id, id=id)
    return DocumentResponse.model_validate(doc)


documents_router = router
