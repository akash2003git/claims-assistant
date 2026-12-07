from typing import Any

from pydantic import BaseModel, Field

from app.modules.documents.models import DocumentStatus, DocumentType


class InsertDocument(BaseModel):
    tenant_id: str
    title: str
    document_type: DocumentType
    content: str
    status: DocumentStatus
    metadata: dict[str, Any] = Field(default_factory=dict)
