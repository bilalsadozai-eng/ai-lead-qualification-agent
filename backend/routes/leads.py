import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from backend.schemas import (
    ExtractedLeadRequirements,
    LeadIntakeRequest,
    LeadScoreResult,
    LeadStatus,
)
from backend.services.rate_limiter import rate_limiter
from backend.services.webhook import trigger_n8n_webhook
from ai.extractor import extract_lead_requirements
from ai.scorer import score_lead

router = APIRouter(prefix="/api/v1/leads", tags=["Leads"])


class LeadIntakeResponse(BaseModel):
    lead_id: str
    status: LeadStatus
    received_at: str
    customer_name: str
    channel: str
    extracted: ExtractedLeadRequirements
    qualification: LeadScoreResult
    automation_triggered: bool
    message: str


@router.post("", response_model=LeadIntakeResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(rate_limiter.check)])
async def create_lead(payload: LeadIntakeRequest) -> LeadIntakeResponse:
    lead_id = f"lead_{uuid.uuid4().hex[:10]}"
    received_at = datetime.now(timezone.utc).isoformat()

    # Step 1: AI Structured Extraction
    extracted = extract_lead_requirements(payload.raw_message)

    # Step 2: Explainable Lead Scoring
    qualification = score_lead(extracted)

    # Step 3: Set Lead Lifecycle Status
    lead_status = (
        LeadStatus.PENDING_APPROVAL
        if qualification.requires_human_review
        else LeadStatus.QUALIFIED
    )

    # Step 4: Notify n8n Automation Pipeline
    webhook_result = await trigger_n8n_webhook(
        event_type="lead.qualified",
        payload={
            "lead_id": lead_id,
            "received_at": received_at,
            "customer_name": payload.customer_name or "Anonymous",
            "contact_info": payload.contact_info,
            "channel": payload.channel.value,
            "status": lead_status.value,
            "extracted": extracted.model_dump(),
            "qualification": qualification.model_dump(),
        },
    )

    return LeadIntakeResponse(
        lead_id=lead_id,
        status=lead_status,
        received_at=received_at,
        customer_name=payload.customer_name or "Anonymous",
        channel=payload.channel.value,
        extracted=extracted,
        qualification=qualification,
        automation_triggered=webhook_result.get("delivered", False),
        message="Lead extracted, scored, and processed successfully."
    )
