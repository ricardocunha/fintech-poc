from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_create_and_get_kyc_case() -> None:
    create = client.post(
        "/api/v1/grc/kyc-cases",
        json={
            "user_id": "app-user",
            "full_name": "John Carter",
            "country_code": "BR",
            "declared_monthly_volume_usd": 3500,
            "wallet_address": "0xabc777888999",
        },
    )
    assert create.status_code == 201
    body = create.json()

    fetched = client.get(f"/api/v1/grc/kyc-cases/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == body["id"]


def test_kyc_case_not_found() -> None:
    response = client.get("/api/v1/grc/kyc-cases/kyc_missing")
    assert response.status_code == 404
