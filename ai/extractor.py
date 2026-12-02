import logging
import re
from google import genai
from google.genai import types
from backend.config import settings
from backend.schemas import ExtractedLeadRequirements
from ai.prompts import EXTRACTION_SYSTEM_PROMPT, build_extraction_user_prompt

logger = logging.getLogger(__name__)


def _fallback_extract(raw_message: str) -> ExtractedLeadRequirements:
    """
    Deterministic offline extractor used when LLM_API_KEY is not yet configured
    or if the external LLM API is temporarily unavailable.
    """
    text_lower = raw_message.lower()

    budget_match = re.search(r"(?:\$|usd|pkr|rs\.?)?\s*(\d{1,3}(?:,\d{3})+|\d{3,6})", text_lower)
    budget = float(budget_match.group(1).replace(",", "")) if budget_match else None

    currency = "PKR" if any(k in text_lower for k in ["pkr", "rs", "rupees"]) else "USD"

    escalation_keywords = ["complaint", "angry", "refund", "lawyer", "scam", "broken", "urgent issue"]
    needs_escalation = any(word in text_lower for word in escalation_keywords)

    timeline = None
    for phrase in ["immediately", "urgent", "this week", "next week", "next month", "asap"]:
        if phrase in text_lower:
            timeline = phrase
            break

    contact_pref = None
    for ch in ["whatsapp", "email", "call", "phone"]:
        if ch in text_lower:
            contact_pref = ch
            break

    clarity = "high" if (budget and timeline) else ("medium" if (budget or timeline) else "low")

    return ExtractedLeadRequirements(
        service_or_product="General Inquiry (Offline Fallback)",
        budget_amount=budget,
        budget_currency=currency,
        location=None,
        timeline_or_urgency=timeline,
        key_requirements=[],
        preferred_contact_method=contact_pref,
        intent_clarity=clarity,
        requires_human_escalation=needs_escalation,
    )


def extract_lead_requirements(raw_message: str) -> ExtractedLeadRequirements:
    """
    Extracts structured requirements from a customer message using Gemini Structured Outputs,
    with safe fallback if no API key is set.
    """
    api_key = settings.llm_api_key.strip()
    if not api_key or api_key == "your_api_key_here":
        logger.info("No live LLM_API_KEY configured; using deterministic fallback extractor.")
        return _fallback_extract(raw_message)

    try:
        client = genai.Client(api_key=api_key)
        system_instruction = EXTRACTION_SYSTEM_PROMPT.format(business_profile=settings.business_profile)
        user_prompt = build_extraction_user_prompt(raw_message)

        response = client.models.generate_content(
            model=settings.llm_model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=ExtractedLeadRequirements,
                temperature=0.1,
                max_output_tokens=512,
            ),
        )
        return ExtractedLeadRequirements.model_validate_json(response.text)
    except Exception as exc:
        logger.error("LLM extraction failed (%s); falling back to offline parser.", exc)
        return _fallback_extract(raw_message)
