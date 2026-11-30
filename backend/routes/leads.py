import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, status
from pydantic import BaseModel
from backend.schemas import LeadIntakeRequest, LeadStatus
from backend.services.rate_limiter import rate_limiter
from backend.services.webhook import trigger_n8n_webhook

router = APIRouter(prefix="/api/v1/leads", tags=["Leads"])


class LeadIntakeResponse(BaseModel):
    lead_id: str
    status: LeadStatus
    received_at: str
    customer_name: str
    channel: str
    automation_triggered: bool
    message: str


@router.post("", response_model=LeadIntakeResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(rate_limiter.check)])
async def create_lead(payload: LeadIntakeRequest) -> LeadIntakeResponse:
    lead_id = f"lead_{uuid.uuid4().hex[:10]}"
    received_at = datetime.now(timezone.utc).isoformat()

    webhook_result = await trigger_n8n_webhook(
        event_type="lead.created",
        payload={
            "lead_id": lead_id,
            "received_at": received_at,
            "customer_name": payload.customer_name or "Anonymous",
            "contact_info": payload.contact_info,
            "channel": payload.channel.value,
            "raw_message": payload.raw_message,
        },
    )

    return LeadIntakeResponse(
        lead_id=lead_id,
        status=LeadStatus.NEW,
        received_at=received_at,
        customer_name=payload.customer_name or "Anonymous",
        channel=payload.channel.value,
        automation_triggered=webhook_result.get("delivered", False),
        message="Lead received and validated successfully."
    )
