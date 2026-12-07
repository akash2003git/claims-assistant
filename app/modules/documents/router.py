from typing import Annotated
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Query, status

from app.core.tenancy import TenantId
from app.infra.db import get_conn
from app.modules.documents import service
from app.modules.documents.schemas import (
    DocumentResponse,
    InsertDocument,
    UpdateDocument,
)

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


@router.get(
    "/{doc_id}", response_model=DocumentResponse, status_code=status.HTTP_200_OK
)
def get_document_by_id(
    doc_id: UUID, tenant_id: TenantId, conn: DbConn
) -> DocumentResponse:
    doc = service.get_document(conn=conn, tenant_id=tenant_id, doc_id=doc_id)
    return DocumentResponse.model_validate(doc)


@router.patch(
    "/{doc_id}", response_model=DocumentResponse, status_code=status.HTTP_200_OK
)
def update_document(
    doc_id: UUID,
    document: UpdateDocument,
    tenant_id: TenantId,
    conn: DbConn,
) -> DocumentResponse:
    doc = service.update_document(
        conn=conn, tenant_id=tenant_id, doc_id=doc_id, payload=document
    )
    return DocumentResponse.model_validate(doc)


@router.delete("/{doc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(doc_id: UUID, tenant_id: TenantId, conn: DbConn) -> None:
    service.delete_document(conn=conn, tenant_id=tenant_id, doc_id=doc_id)


documents_router = router
