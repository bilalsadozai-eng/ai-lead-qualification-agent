import logging
from google import genai
from google.genai import types
from backend.config import settings
from backend.schemas import ExtractedLeadRequirements, LeadScoreResult
from rag.matcher import CatalogMatch

logger = logging.getLogger(__name__)

RESPONDER_SYSTEM_PROMPT = """
You are a helpful, accurate Sales & Solutions Advisor for a business (profile: {business_profile}).
Write a concise, polite, personalized response to the customer inquiry.

STRICT GROUNDING RULES:
1. Recommend ONLY offerings provided in the <verified_catalog_matches> section below.
2. NEVER invent prices, discounts, timelines, or services not explicitly listed in <verified_catalog_matches>.
3. Keep the response clear, warm, and under 140 words, ending with one clear next step (e.g., confirming a quick discovery call or preferred channel).
"""


def _fallback_reply(
    customer_name: str,
    extracted: ExtractedLeadRequirements,
    qualification: LeadScoreResult,
    matches: list[CatalogMatch],
) -> str:
    name = customer_name if customer_name and customer_name != "Anonymous" else "there"

    if extracted.requires_human_escalation:
        return (
            f"Hi {name}, thank you for reaching out. We take your concern seriously and have prioritized "
            f"your request for immediate review by a senior team specialist, who will contact you shortly."
        )

    if not matches:
        return (
            f"Hi {name}, thank you for your inquiry! Our team is reviewing your requirements and will "
            f"follow up with tailored options shortly."
        )

    top = matches[0]
    next_step = (
        "Our specialist is reviewing your project details and will reach out shortly to confirm scope."
        if qualification.requires_human_review
        else f"Would you like to proceed with a quick call via {extracted.preferred_contact_method or 'your preferred channel'}?"
    )
    return (
        f"Hi {name}, thanks for reaching out! Based on your requirements, our best-fit option is "
        f"'{top.title}' (starting at {top.currency} {top.starting_price:,.0f}, estimated delivery: "
        f"{top.delivery_days} days) ? {top.description} {next_step}"
    )


def generate_grounded_reply(
    customer_name: str,
    raw_message: str,
    extracted: ExtractedLeadRequirements,
    qualification: LeadScoreResult,
    matches: list[CatalogMatch],
) -> str:
    """
    Generates a customer reply strictly grounded in retrieved catalog matches.
    Uses Gemini when configured, or deterministic grounded templates offline.
    """
    if extracted.requires_human_escalation:
        return _fallback_reply(customer_name, extracted, qualification, matches)

    api_key = settings.llm_api_key.strip()
    if not api_key or api_key == "your_api_key_here":
        return _fallback_reply(customer_name, extracted, qualification, matches)

    try:
        client = genai.Client(api_key=api_key)
        catalog_context = "\n".join(
            f"- [{m.item_id}] {m.title}: {m.description} | Price: {m.currency} {m.starting_price} | Delivery: {m.delivery_days} days"
            for m in matches
        )
        safe_msg = raw_message.replace("</customer_inquiry>", "[closed_tag]")
        user_prompt = (
            f"Customer Name: {customer_name}\n"
            f"<customer_inquiry>\n{safe_msg}\n</customer_inquiry>\n\n"
            f"<verified_catalog_matches>\n{catalog_context}\n</verified_catalog_matches>"
        )

        response = client.models.generate_content(
            model=settings.llm_model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=RESPONDER_SYSTEM_PROMPT.format(business_profile=settings.business_profile),
                temperature=0.3,
                max_output_tokens=250,
            ),
        )
        return response.text.strip()
    except Exception as exc:
        logger.error("LLM reply generation failed (%s); using grounded fallback.", exc)
        return _fallback_reply(customer_name, extracted, qualification, matches)
