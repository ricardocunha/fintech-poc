from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_and_fetch_payment() -> None:
    create_resp = client.post(
        "/api/v1/payments",
        json={
            "user_id": "user-777",
            "amount_usd": 100.0,
            "destination_wallet": "0xabc000000001",
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()

    get_resp = client.get(f"/api/v1/payments/{created['id']}")
    assert get_resp.status_code == 200
    fetched = get_resp.json()

    assert fetched["id"] == created["id"]
    assert fetched["risk_score"] == created["risk_score"]


def test_gcp_meta() -> None:
    response = client.get("/api/v1/meta/gcp")

    assert response.status_code == 200
    payload = response.json()
    assert payload["runtime"] == "Cloud Run"
    assert payload["event_stream"] == "Pub/Sub"
