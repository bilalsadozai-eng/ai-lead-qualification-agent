import json
import re
from pathlib import Path
from pydantic import BaseModel
from backend.config import settings
from backend.schemas import ExtractedLeadRequirements

CATALOG_DIR = Path(__file__).resolve().parent / "catalogs"


class CatalogMatch(BaseModel):
    item_id: str
    title: str
    category: str
    description: str
    starting_price: float
    currency: str
    delivery_days: int
    match_score: int
    match_reason: str


def load_catalog(profile_name: str | None = None) -> list[dict]:
    active_profile = profile_name or settings.business_profile
    catalog_path = CATALOG_DIR / f"{active_profile}.json"
    if not catalog_path.exists():
        catalog_path = CATALOG_DIR / "general_service.json"
    return json.loads(catalog_path.read_text(encoding="utf-8"))


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9\-]{2,}", text.lower()))


def match_catalog_items(
    raw_message: str,
    extracted: ExtractedLeadRequirements,
    top_k: int = 2,
    profile_name: str | None = None,
) -> list[CatalogMatch]:
    """
    Retrieves and ranks the top-K verified offerings from the business catalog
    based on semantic keyword overlap and customer budget compatibility.
    """
    catalog = load_catalog(profile_name)
    query_text = f"{raw_message} {extracted.service_or_product or ''} {' '.join(extracted.key_requirements)} {extracted.location or ''}"
    query_tokens = _tokenize(query_text)

    scored_items: list[CatalogMatch] = []
    for item in catalog:
        item_tokens = _tokenize(
            f"{item['title']} {item['category']} {item['description']} {' '.join(item.get('tags', []))}"
        )
        overlap = query_tokens.intersection(item_tokens)
        keyword_pts = min(60, len(overlap) * 15)

        budget_pts = 20
        budget_note = "Budget unspecified"
        if extracted.budget_amount is not None:
            if extracted.budget_amount >= item["starting_price"]:
                budget_pts = 40
                budget_note = f"Fits budget ({extracted.budget_amount} >= {item['starting_price']})"
            elif extracted.budget_amount >= item["starting_price"] * 0.7:
                budget_pts = 20
                budget_note = f"Close to starting price ({item['starting_price']})"
            else:
                budget_pts = 5
                budget_note = f"Above stated budget ({item['starting_price']})"

        total_match = min(100, keyword_pts + budget_pts)
        matched_terms = ", ".join(sorted(overlap)[:4]) if overlap else "general catalog fit"
        reason = f"Matched terms: [{matched_terms}]; {budget_note}."

        scored_items.append(
            CatalogMatch(
                item_id=item["item_id"],
                title=item["title"],
                category=item["category"],
                description=item["description"],
                starting_price=item["starting_price"],
                currency=item["currency"],
                delivery_days=item["delivery_days"],
                match_score=total_match,
                match_reason=reason,
            )
        )

    scored_items.sort(
        key=lambda x: (x.match_score, x.starting_price if extracted.budget_amount is not None else -x.starting_price),
        reverse=True,
    )
    return scored_items[:top_k]
