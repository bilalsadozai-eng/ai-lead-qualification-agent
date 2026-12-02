from backend.config import settings
from backend.schemas import ExtractedLeadRequirements, LeadPriority, LeadScoreResult

BUSINESS_PROFILES: dict[str, dict] = {
    "general_service": {
        "min_target_budget": 500.0,
        "high_value_budget": 2000.0,
    },
    "real_estate": {
        "min_target_budget": 1000.0,
        "high_value_budget": 5000.0,
    },
    "b2b_agency": {
        "min_target_budget": 1500.0,
        "high_value_budget": 5000.0,
    },
}


def score_lead(extracted: ExtractedLeadRequirements, profile_name: str | None = None) -> LeadScoreResult:
    """
    Computes a transparent 0-100 lead qualification score with per-factor breakdown
    and human-readable explanations.
    """
    active_profile_key = profile_name or settings.business_profile
    profile = BUSINESS_PROFILES.get(active_profile_key, BUSINESS_PROFILES["general_service"])

    breakdown: dict[str, int] = {}
    reasons: list[str] = []

    # 1. Intent Clarity (Max 30 pts)
    clarity = (extracted.intent_clarity or "low").lower()
    if clarity == "high":
        breakdown["intent_clarity"] = 30
        reasons.append("High intent clarity with concrete project details (+30).")
    elif clarity == "medium":
        breakdown["intent_clarity"] = 18
        reasons.append("Moderate intent clarity (+18).")
    else:
        breakdown["intent_clarity"] = 8
        reasons.append("Low/vague intent clarity (+8).")

    # 2. Budget Fit (Max 35 pts)
    budget = extracted.budget_amount
    if budget is None:
        breakdown["budget_fit"] = 10
        reasons.append("No explicit budget stated (+10 baseline).")
    elif budget >= profile["high_value_budget"]:
        breakdown["budget_fit"] = 35
        reasons.append(f"High-value budget ({budget} {extracted.budget_currency}) exceeds target tier (+35).")
    elif budget >= profile["min_target_budget"]:
        breakdown["budget_fit"] = 25
        reasons.append(f"Budget ({budget} {extracted.budget_currency}) meets minimum threshold (+25).")
    else:
        breakdown["budget_fit"] = 12
        reasons.append(f"Budget ({budget} {extracted.budget_currency}) is below standard minimum (+12).")

    # 3. Timeline / Urgency (Max 20 pts)
    timeline = (extracted.timeline_or_urgency or "").lower()
    if any(k in timeline for k in ["immediately", "urgent", "asap", "this week", "next week"]):
        breakdown["urgency"] = 20
        reasons.append(f"Near-term urgency detected ('{extracted.timeline_or_urgency}') (+20).")
    elif timeline:
        breakdown["urgency"] = 14
        reasons.append(f"Defined timeline ('{extracted.timeline_or_urgency}') (+14).")
    else:
        breakdown["urgency"] = 5
        reasons.append("No timeline specified (+5).")

    # 4. Completeness & Contact Preference (Max 15 pts)
    completeness = 5
    if extracted.preferred_contact_method:
        completeness += 5
        reasons.append(f"Preferred contact channel specified ({extracted.preferred_contact_method}) (+5).")
    if extracted.location or extracted.key_requirements:
        completeness += 5
        reasons.append("Additional scope/location constraints provided (+5).")
    breakdown["completeness"] = completeness

    total_score = min(100, sum(breakdown.values()))

    # Priority classification & Human-in-the-Loop Escalation Gate
    if extracted.requires_human_escalation:
        priority = LeadPriority.ESCALATED
        requires_review = True
        reasons.append("ESCALATION FLAG: Sensitive/complaint signal detected; routed to human operator.")
    elif total_score >= 75:
        priority = LeadPriority.HOT
        requires_review = True
        reasons.append("HOT LEAD (75+): High qualification score; queued for human approval before outreach.")
    elif total_score >= 45:
        priority = LeadPriority.WARM
        requires_review = False
    else:
        priority = LeadPriority.COLD
        requires_review = False

    return LeadScoreResult(
        total_score=total_score,
        priority=priority,
        breakdown=breakdown,
        reasons=reasons,
        requires_human_review=requires_review,
    )
