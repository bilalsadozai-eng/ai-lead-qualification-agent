from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from backend.main import app
from database.session import Base, get_db

SQLALCHEMY_TEST_URL = "sqlite:///:memory:"
test_engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
Base.metadata.create_all(bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_persist_list_and_approve_lead():
    # 1. Create a hot lead
    create_resp = client.post(
        "/api/v1/leads",
        json={
            "customer_name": "Zainab Malik",
            "contact_info": "zainab@enterprise.pk",
            "channel": "whatsapp",
            "raw_message": "Need an AI customer intake system urgently this week with a $2500 budget via whatsapp."
        },
    )
    assert create_resp.status_code == 201
    lead_id = create_resp.json()["lead_id"]

    # 2. List leads and verify persistence
    list_resp = client.get("/api/v1/leads")
    assert list_resp.status_code == 200
    assert any(item["lead_id"] == lead_id for item in list_resp.json())

    # 3. Approve lead (Human-in-the-loop gate)
    patch_resp = client.patch(
        f"/api/v1/leads/{lead_id}/status",
        json={"status": "approved", "actor": "sales_manager", "notes": "Verified enterprise budget."},
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["new_status"] == "approved"

    # 4. Verify audit trail recorded both creation and human approval
    detail_resp = client.get(f"/api/v1/leads/{lead_id}")
    assert detail_resp.status_code == 200
    logs = detail_resp.json()["audit_logs"]
    assert len(logs) == 2
    assert logs[1]["actor"] == "sales_manager"
