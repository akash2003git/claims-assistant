from typing import Annotated, Any
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StringConstraints

from app.modules.documents.models import DocumentStatus, DocumentType


class InsertDocument(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
    document_type: DocumentType
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    status: DocumentStatus = DocumentStatus.ACTIVE
    metadata: dict[str, Any] = Field(default_factory=dict)


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    document_type: DocumentType
    content: str
    status: DocumentStatus
    metadata: dict[str, Any]
    created_at: AwareDatetime
    updated_at: AwareDatetime
