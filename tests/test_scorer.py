from fastapi.testclient import TestClient
from backend.main import app
from backend.schemas import ExtractedLeadRequirements, LeadPriority
from ai.scorer import score_lead

client = TestClient(app)


def test_hot_lead_scoring():
    extracted = ExtractedLeadRequirements(
        service_or_product="AI Lead Agent",
        budget_amount=2500.0,
        budget_currency="USD",
        timeline_or_urgency="next week",
        preferred_contact_method="whatsapp",
        intent_clarity="high",
        requires_human_escalation=False,
    )
    result = score_lead(extracted)
    assert result.total_score == 95
    assert result.priority == LeadPriority.HOT
    assert result.requires_human_review is True


def test_escalation_overrides_priority():
    extracted = ExtractedLeadRequirements(
        intent_clarity="low",
        requires_human_escalation=True,
    )
    result = score_lead(extracted)
    assert result.priority == LeadPriority.ESCALATED
    assert result.requires_human_review is True


def test_end_to_end_lead_qualification_api():
    payload = {
        "customer_name": "Bilal Ahmed",
        "contact_info": "bilal@company.com",
        "channel": "web_form",
        "raw_message": "We need an AI qualification bot urgently this week with a budget of $3000 via email."
    }
    response = client.post("/api/v1/leads", json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "pending_approval"
    assert body["qualification"]["total_score"] >= 75
    assert body["qualification"]["priority"] == "hot"
