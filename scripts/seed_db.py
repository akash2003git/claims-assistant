"""Seed Neon/local Postgres with sample multi-tenant Indian insurance claims data."""

import os
import pathlib
import sys

import psycopg
from dotenv import load_dotenv

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.modules.documents.models import DocumentStatus, DocumentType  # noqa: E402
from app.modules.documents.repo import insert_document  # noqa: E402
from app.modules.traces.models import TraceStatus  # noqa: E402
from app.modules.traces.repo import insert_trace  # noqa: E402

load_dotenv(ROOT_DIR / ".env")

SAMPLE_DOCUMENTS = [
    {
        "tenant_id": "star_health",
        "title": "Star Comprehensive Health Policy Wording 2026",
        "document_type": DocumentType.POLICY_WORDING,
        "status": DocumentStatus.ACTIVE,
        "content": (
            "Section 2.1 Room Rent Limit: Single Private A/C room up to 1% of Sum Insured "
            "per day; ICU charges covered at actuals. Section 4.2 Specific Waiting Period: "
            "24 months for cataract, hernia, joint replacement, and sinusitis. "
            "Pre-hospitalization covered up to 60 days; post-hospitalization up to 90 days."
        ),
        "metadata": {
            "insurer": "Star Health",
            "product_code": "SCHP-2026",
            "effective_year": 2026,
            "language": "en",
        },
    },
    {
        "tenant_id": "star_health",
        "title": "IRDAI Master Circular on Health Insurance Claims 2024",
        "document_type": DocumentType.IRDAI_CIRCULAR,
        "status": DocumentStatus.ACTIVE,
        "content": (
            "IRDAI/HLT/CIR/2024/110: Insurers shall decide on cashless pre-authorization "
            "requests within 1 hour of receipt from the network hospital. Final discharge "
            "authorization shall be granted within 3 hours of receiving final bill and "
            "discharge summary. Moratorium period after continuous coverage is 60 months."
        ),
        "metadata": {
            "circular_no": "IRDAI/HLT/CIR/2024/110",
            "effective_date": "2024-05-29",
            "language": "en",
        },
    },
    {
        "tenant_id": "star_health",
        "title": "Claim Form Part A/B — CLM-2026-8812 (Ramesh Kumar)",
        "document_type": DocumentType.CLAIM_FORM,
        "status": DocumentStatus.ACTIVE,
        "content": (
            "Claim ID: CLM-2026-8812 | Policy No: SH-POL-99421 | Hospital: Apollo Spectra "
            "Bengaluru | Diagnosis: Left Eye Cataract (Phacoemulsification) | Policy Start: "
            "2023-02-10 | Admission Date: 2026-11-18 | Total Billed: INR 68,500 | "
            "Consumables / Non-payable items: INR 4,200."
        ),
        "metadata": {
            "claim_id": "CLM-2026-8812",
            "policy_no": "SH-POL-99421",
            "city": "Bengaluru",
            "claimed_inr": 68500,
        },
    },
    {
        "tenant_id": "star_health",
        "title": "Grievance Email — Cashless Delay CLM-2026-8812",
        "document_type": DocumentType.CLAIM_EMAIL,
        "status": DocumentStatus.ACTIVE,
        "content": (
            "Sir mera cashless request 5 hours se pending hai, hospital discharge rok raha hai. "
            "Policy no SH-POL-99421 hai aur policy 3 saal se active hai. IRDAI rule ke hisaab "
            "se 3 hours mein approval milna chahiye tha. Please urgent check karein."
        ),
        "metadata": {
            "claim_id": "CLM-2026-8812",
            "channel": "email",
            "language": "en-hi",
        },
    },
    {
        "tenant_id": "star_health",
        "title": "Star Comprehensive Health Policy Wording 2023 (Superseded)",
        "document_type": DocumentType.POLICY_WORDING,
        "status": DocumentStatus.ARCHIVED,
        "content": (
            "Legacy 2023 policy wording superseded by 2026 edition. Moratorium period "
            "prior to 2024 IRDAI circular was 96 months."
        ),
        "metadata": {
            "insurer": "Star Health",
            "product_code": "SCHP-2023",
            "effective_year": 2023,
            "language": "en",
        },
    },
    {
        "tenant_id": "hdfc_ergo",
        "title": "Optima Secure Policy Wording 2026",
        "document_type": DocumentType.POLICY_WORDING,
        "status": DocumentStatus.ACTIVE,
        "content": (
            "Optima Secure 2X Cover applies from Day 1 on Base Sum Insured. "
            "Room category: Any room except suite/deluxe presidential suite. "
            "Non-medical consumables covered only when Protector Rider is opted."
        ),
        "metadata": {
            "insurer": "HDFC ERGO",
            "product_code": "OS-2026",
            "effective_year": 2026,
            "language": "en",
        },
    },
    {
        "tenant_id": "hdfc_ergo",
        "title": "Reimbursement Query — Consumables Deduction CLM-HE-4409",
        "document_type": DocumentType.CLAIM_EMAIL,
        "status": DocumentStatus.ACTIVE,
        "content": (
            "Hello team, claim CLM-HE-4409 mein INR 12,400 deduct hua hai non-payable items "
            "bol ke, lekin mere policy mein Protector Rider active hai. Attached hospital "
            "breakup PDF dobara verify kijiye."
        ),
        "metadata": {
            "claim_id": "CLM-HE-4409",
            "channel": "email",
            "language": "en-hi",
        },
    },
]

SAMPLE_TRACES = [
    {
        "tenant_id": "star_health",
        "operation": "documents.create",
        "status": TraceStatus.OK,
        "latency_ms": 42,
        "error_message": None,
        "metadata": {"source": "seed"},
    },
    {
        "tenant_id": "star_health",
        "operation": "documents.create",
        "status": TraceStatus.ERROR,
        "latency_ms": 18,
        "error_message": "Document with title 'Star Comprehensive Health Policy Wording 2026' already exists",
        "metadata": {"source": "seed"},
    },
    {
        "tenant_id": "star_health",
        "operation": "documents.list",
        "status": TraceStatus.OK,
        "latency_ms": 12,
        "error_message": None,
        "metadata": {"source": "seed", "count": 5},
    },
    {
        "tenant_id": "hdfc_ergo",
        "operation": "documents.create",
        "status": TraceStatus.OK,
        "latency_ms": 37,
        "error_message": None,
        "metadata": {"source": "seed"},
    },
]


def main() -> None:
    database_url = os.environ.get("DATABASE_URL", "").strip()
    if not database_url:
        raise RuntimeError("DATABASE_URL environment variable is required")

    with psycopg.connect(database_url) as conn:
        with conn.transaction():
            conn.execute("TRUNCATE TABLE documents, traces;")

            for doc in SAMPLE_DOCUMENTS:
                insert_document(conn=conn, **doc)

            # Seed one soft-deleted doc to verify active-only queries filter it out
            deleted_doc = insert_document(
                conn=conn,
                tenant_id="star_health",
                title="Draft Duplicate Upload (Soft Deleted)",
                document_type=DocumentType.CLAIM_FORM,
                status=DocumentStatus.ACTIVE,
                content="Temporary test upload marked as soft-deleted.",
                metadata={"source": "seed"},
            )
            conn.execute(
                "UPDATE documents SET is_deleted = TRUE WHERE id = %(id)s;",
                {"id": deleted_doc.id},
            )

            for trace in SAMPLE_TRACES:
                insert_trace(conn=conn, **trace)

    print(
        f"Seeded {len(SAMPLE_DOCUMENTS) + 1} documents (1 soft-deleted) "
        f"and {len(SAMPLE_TRACES)} traces across 2 tenants."
    )


if __name__ == "__main__":
    main()
