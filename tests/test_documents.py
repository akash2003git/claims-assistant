from datetime import datetime
from uuid import UUID

from app.modules.documents.models import DocumentStatus, DocumentType

STAR_HEADERS = {"X-Tenant-ID": "star_health"}
HDFC_HEADERS = {"X-Tenant-ID": "hdfc_ergo"}


def _make_payload(title: str, content: str = "Sample policy content") -> dict:
    return {
        "title": title,
        "document_type": DocumentType.POLICY_WORDING.value,
        "status": DocumentStatus.ACTIVE.value,
        "content": content,
        "metadata": {
            "insurer": "Star Health",
            "product_code": "SCHP-2026",
            "effective_year": 2026,
            "language": "en",
        },
    }


def _create_doc(client, headers: dict, title: str, content: str = "Sample policy content") -> dict:
    res = client.post("/documents", headers=headers, json=_make_payload(title, content))
    assert res.status_code == 201
    return res.json()


def test_documents_create_and_get(client):
    payload = _make_payload(
        title="Star Comprehensive Health Policy Wording 2026",
        content=(
            "Section 2.1 Room Rent Limit: Single Private A/C room up to 1% of Sum Insured "
            "per day; ICU charges covered at actuals. Section 4.2 Specific Waiting Period: "
            "24 months for cataract, hernia, joint replacement, and sinusitis. "
            "Pre-hospitalization covered up to 60 days; post-hospitalization up to 90 days."
        ),
    )

    create_response = client.post("/documents", headers={"X-tenant-id": "star_health"}, json=payload)
    assert create_response.status_code == 201
    created_data = create_response.json()

    doc_id = created_data["id"]
    assert UUID(doc_id)
    assert created_data["title"] == payload["title"]
    assert created_data["document_type"] == payload["document_type"]
    assert created_data["status"] == payload["status"]
    assert created_data["content"] == payload["content"]
    assert created_data["metadata"] == payload["metadata"]
    assert datetime.fromisoformat(created_data["created_at"]).tzinfo is not None
    assert datetime.fromisoformat(created_data["updated_at"]).tzinfo is not None
    assert "tenant_id" not in created_data
    assert "is_deleted" not in created_data

    get_response = client.get(f"/documents/{doc_id}", headers=STAR_HEADERS)
    assert get_response.status_code == 200
    assert get_response.json() == created_data


def test_documents_list(client):
    doc1 = _create_doc(client, STAR_HEADERS, "Star Comprehensive Health Policy Wording 2026 v1")
    doc2 = _create_doc(client, STAR_HEADERS, "Star Comprehensive Health Policy Wording 2026 v2")
    _create_doc(client, HDFC_HEADERS, "HDFC Optima Secure Policy 2026")

    list_res = client.get("/documents", headers=STAR_HEADERS)
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) == 2
    assert [d["id"] for d in items] == [doc2["id"], doc1["id"]]

    page_res = client.get("/documents?limit=1&offset=1", headers=STAR_HEADERS)
    assert page_res.status_code == 200
    assert [d["id"] for d in page_res.json()] == [doc1["id"]]

    invalid_limit_res = client.get("/documents?limit=21", headers=STAR_HEADERS)
    assert invalid_limit_res.status_code == 422


def test_documents_patch_partial_null_guard_and_conflict(client):
    doc_a = _create_doc(client, STAR_HEADERS, "Policy A", content="Original content A")
    doc_b = _create_doc(client, STAR_HEADERS, "Policy B", content="Original content B")

    patch_res = client.patch(
        f"/documents/{doc_a['id']}",
        headers=STAR_HEADERS,
        json={"title": "Policy A Revised"},
    )
    assert patch_res.status_code == 200
    patched = patch_res.json()
    assert patched["title"] == "Policy A Revised"
    assert patched["content"] == "Original content A"
    assert patched["metadata"] == doc_a["metadata"]
    assert patched["created_at"] == doc_a["created_at"]
    assert datetime.fromisoformat(patched["updated_at"]) > datetime.fromisoformat(
        doc_a["updated_at"]
    )

    null_res = client.patch(
        f"/documents/{doc_a['id']}",
        headers=STAR_HEADERS,
        json={"title": None},
    )
    assert null_res.status_code == 422

    conflict_res = client.patch(
        f"/documents/{doc_a['id']}",
        headers=STAR_HEADERS,
        json={"title": doc_b["title"]},
    )
    assert conflict_res.status_code == 409


def test_documents_soft_delete_and_title_reuse(client):
    doc = _create_doc(client, STAR_HEADERS, "Policy X")

    first_del = client.delete(f"/documents/{doc['id']}", headers=STAR_HEADERS)
    assert first_del.status_code == 204

    second_del = client.delete(f"/documents/{doc['id']}", headers=STAR_HEADERS)
    assert second_del.status_code == 404

    get_deleted = client.get(f"/documents/{doc['id']}", headers=STAR_HEADERS)
    assert get_deleted.status_code == 404

    list_res = client.get("/documents", headers=STAR_HEADERS)
    assert list_res.status_code == 200
    assert list_res.json() == []

    recreated = _create_doc(client, STAR_HEADERS, "Policy X")
    assert recreated["id"] != doc["id"]


def test_documents_tenancy_header_and_cross_tenant_isolation(client):
    missing_header = client.get("/documents")
    assert missing_header.status_code == 400

    blank_header = client.get("/documents", headers={"X-Tenant-ID": "   "})
    assert blank_header.status_code == 400

    star_doc = _create_doc(client, STAR_HEADERS, "Shared Title")

    dup_same_tenant = client.post(
        "/documents", headers=STAR_HEADERS, json=_make_payload("Shared Title")
    )
    assert dup_same_tenant.status_code == 409

    same_title_other_tenant = _create_doc(client, HDFC_HEADERS, "Shared Title")
    assert same_title_other_tenant["id"] != star_doc["id"]

    assert client.get(f"/documents/{star_doc['id']}", headers=HDFC_HEADERS).status_code == 404
    assert (
        client.patch(
            f"/documents/{star_doc['id']}",
            headers=HDFC_HEADERS,
            json={"title": "Hijacked"},
        ).status_code
        == 404
    )
    assert client.delete(f"/documents/{star_doc['id']}", headers=HDFC_HEADERS).status_code == 404

    still_intact = client.get(f"/documents/{star_doc['id']}", headers=STAR_HEADERS)
    assert still_intact.status_code == 200
    assert still_intact.json()["title"] == "Shared Title"
