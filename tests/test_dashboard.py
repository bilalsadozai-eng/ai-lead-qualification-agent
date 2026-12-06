from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_command_center_dashboard_loads():
    response = client.get("/")
    assert response.status_code == 200
    assert "AI Lead Qualification & Automation Command Center" in response.text
