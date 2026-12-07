from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints

from app.modules.documents.models import DocumentStatus, DocumentType


class InsertDocument(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]
    document_type: DocumentType
    content: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    status: DocumentStatus = DocumentStatus.ACTIVE
    metadata: dict[str, Any] = Field(default_factory=dict)
