from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4

from pydantic import AwareDatetime, Field
from pydantic.dataclasses import dataclass


class DocumentType(StrEnum):
    POLICY_WORDING = "policy_wording"
    IRDAI_CIRCULAR = "irdai_circular"
    CLAIM_FORM = "claim_form"
    CLAIM_EMAIL = "claim_email"


class DocumentStatus(StrEnum):
    ACTIVE = "ACTIVE"
    ARCHIVED = "ARCHIVED"


@dataclass
class Document:
    tenant_id: str
    title: str
    document_type: DocumentType
    content: str
    status: DocumentStatus
    is_deleted: bool
    metadata: dict[str, Any] = Field(default_factory=dict)
    id: UUID = Field(default_factory=uuid4)
    created_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: AwareDatetime = Field(default_factory=lambda: datetime.now(UTC))
