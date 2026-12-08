def test_traces_logged_for_document_ok_and_error_and_tenant_scoped(client):
    headers = {"X-Tenant-ID": "star_health"}
    valid_payload = {
        "title": "IRDAI Master Circular 2026",
        "document_type": "irdai_circular",
        "status": "ACTIVE",
        "content": "Cashless authorization timeline: 1 hour.",
        "metadata": {"source": "irdai"},
    }

    ok_res = client.post("/documents", headers=headers, json=valid_payload)
    assert ok_res.status_code == 201

    dup_res = client.post("/documents", headers=headers, json=valid_payload)
    assert dup_res.status_code == 409

    invalid_res = client.post(
        "/documents",
        headers=headers,
        json={"title": "Missing Content", "document_type": "irdai_circular"},
    )
    assert invalid_res.status_code == 422

    traces_res = client.get("/traces", headers=headers)
    assert traces_res.status_code == 200
    traces = traces_res.json()
    assert len(traces) == 2

    assert [(t["operation"], t["status"]) for t in traces] == [
        ("documents.create", "error"),
        ("documents.create", "ok"),
    ]
    assert traces[0]["error_message"] is not None
    assert traces[1]["error_message"] is None
    assert all(t["tenant_id"] == "star_health" and t["latency_ms"] >= 0 for t in traces)

    other_tenant_res = client.get("/traces", headers={"X-Tenant-ID": "hdfc_ergo"})
    assert other_tenant_res.status_code == 200
    assert other_tenant_res.json() == []


def test_traces_create_and_validation(client):
    headers = {"X-Tenant-ID": "hdfc_ergo"}
    payload = {
        "operation": "manual.check",
        "status": "ok",
        "latency_ms": 12,
        "metadata": {"note": "smoke"},
    }

    create_res = client.post("/traces", headers=headers, json=payload)
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["tenant_id"] == "hdfc_ergo"
    assert created["operation"] == "manual.check"
    assert created["status"] == "ok"
    assert created["latency_ms"] == 12

    assert client.get("/traces", headers=headers).json()[0]["id"] == created["id"]
    assert client.get("/traces?limit=501", headers=headers).status_code == 422
    assert client.get("/traces").status_code == 400
