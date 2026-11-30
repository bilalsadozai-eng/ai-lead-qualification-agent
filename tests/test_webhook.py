from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


@patch("backend.routes.leads.trigger_n8n_webhook", new_callable=AsyncMock)
def test_lead_triggers_webhook(mock_webhook):
    mock_webhook.return_value = {"delivered": True, "attempt": 1, "status_code": 200}

    payload = {
        "customer_name": "Usman Tariq",
        "contact_info": "+923215556677",
        "channel": "whatsapp",
        "raw_message": "Need an AI customer support agent for our e-commerce store next week."
    }
    response = client.post("/api/v1/leads", json=payload)
    assert response.status_code == 201
    assert response.json()["automation_triggered"] is True
    mock_webhook.assert_called_once()
