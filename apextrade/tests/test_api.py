from fastapi.testclient import TestClient

from apextrade_api import main


def test_health_is_public_and_paper_only():
    response = TestClient(main.app).get("/health")
    assert response.status_code == 200
    assert response.json()["execution_mode"] == "PAPER_ONLY"


def test_private_endpoint_requires_configured_key(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "test-secret")
    client = TestClient(main.app)
    assert client.get("/v1/markets").status_code == 401
    response = client.get("/v1/markets", headers={"X-API-Key": "test-secret"})
    assert response.status_code == 200
    assert all(item["source"] == "STATIC_DEVELOPMENT_FIXTURE" for item in response.json())


def test_order_requires_paper_acknowledgement(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "test-secret")
    client = TestClient(main.app)
    response = client.post(
        "/v1/orders",
        headers={"X-API-Key": "test-secret"},
        json={
            "order": {
                "client_order_id": "api-test-order-0001",
                "symbol": "EURUSD",
                "side": "BUY",
                "quantity": "100",
            },
            "acknowledged_paper_mode": False,
        },
    )
    assert response.status_code == 400
