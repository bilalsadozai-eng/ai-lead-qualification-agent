from backend.schemas import ExtractedLeadRequirements
from rag.matcher import match_catalog_items
from ai.responder import generate_grounded_reply
from ai.scorer import score_lead


def test_catalog_matcher_ranks_best_fit():
    extracted = ExtractedLeadRequirements(
        service_or_product="AI Lead Qualification & n8n",
        budget_amount=2000.0,
        budget_currency="USD",
        intent_clarity="high",
    )
    matches = match_catalog_items(
        "We need an AI lead qualification and n8n automation agent for our CRM.",
        extracted,
        top_k=2,
        profile_name="general_service",
    )
    assert len(matches) == 2
    assert matches[0].item_id == "SRV-002"
    assert matches[0].starting_price == 1800


def test_domain_agnostic_real_estate_profile():
    extracted = ExtractedLeadRequirements(
        service_or_product="Apartment in Islamabad",
        budget_amount=1500.0,
        location="F-10 Islamabad",
    )
    matches = match_catalog_items(
        "Looking for a 2 bedroom apartment in F-10 Islamabad.",
        extracted,
        top_k=1,
        profile_name="real_estate",
    )
    assert matches[0].item_id == "RE-101"


def test_grounded_reply_includes_verified_price():
    extracted = ExtractedLeadRequirements(
        service_or_product="AI Lead Qualification",
        budget_amount=2000.0,
        budget_currency="USD",
        intent_clarity="high",
    )
    qual = score_lead(extracted)
    matches = match_catalog_items("AI lead qualification n8n automation", extracted, top_k=1)
    reply = generate_grounded_reply("Hamza", "AI lead qualification n8n automation", extracted, qual, matches)
    assert "Full AI Lead Qualification & n8n Automation Engine" in reply
    assert "1,800" in reply
