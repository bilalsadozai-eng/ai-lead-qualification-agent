from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_lead_success():
    payload = {
        "customer_name": "Sara Khan",
        "contact_info": "sara@example.com",
        "channel": "web_form",
        "raw_message": "We need an automated lead qualification bot for our real estate agency with a $2000 budget."
    }
    response = client.post("/api/v1/leads", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["lead_id"].startswith("lead_")
    assert data["status"] in ("qualified", "pending_approval")


def test_create_lead_validation_error():
    response = client.post("/api/v1/leads", json={"contact_info": "abc", "raw_message": "short"})
    assert response.status_code == 422
