from typing import Annotated, Any
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

from app.modules.documents.models import DocumentStatus, DocumentType

TitleStr = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)
]
ContentStr = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class InsertDocument(BaseModel):
    title: TitleStr
    document_type: DocumentType
    content: ContentStr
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


class UpdateDocument(BaseModel):
    title: TitleStr | None = None
    content: ContentStr | None = None
    status: DocumentStatus | None = None
    document_type: DocumentType | None = None
    metadata: dict[str, Any] | None = None

    @model_validator(mode="after")
    def reject_explicit_nulls(self) -> "UpdateDocument":
        null_fields = [
            field for field in self.model_fields_set if getattr(self, field) is None
        ]
        if null_fields:
            raise ValueError(f"Fields cannot be null: {', '.join(sorted(null_fields))}")
        return self
