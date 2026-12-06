import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from backend.config import settings
from backend.schemas import (
    ExtractedLeadRequirements,
    LeadIntakeRequest,
    LeadPriority,
    LeadScoreResult,
    LeadStatus,
)
from backend.services.rate_limiter import rate_limiter
from backend.services.webhook import trigger_n8n_webhook
from ai.extractor import extract_lead_requirements
from ai.scorer import score_lead
from ai.responder import generate_grounded_reply
from rag.matcher import CatalogMatch, match_catalog_items
from database.models import Lead, LeadAuditLog
from database.session import get_db

router = APIRouter(prefix="/api/v1/leads", tags=["Leads"])


class LeadIntakeResponse(BaseModel):
    lead_id: str
    status: LeadStatus
    received_at: str
    customer_name: str
    channel: str
    extracted: ExtractedLeadRequirements
    qualification: LeadScoreResult
    recommended_matches: list[CatalogMatch]
    draft_reply: str
    automation_triggered: bool
    message: str


class LeadStatusUpdateRequest(BaseModel):
    status: LeadStatus
    actor: str = Field(default="operator", min_length=2, max_length=64)
    notes: Optional[str] = Field(default=None, max_length=500)


class LeadSummaryResponse(BaseModel):
    lead_id: str
    customer_name: str
    contact_info: str
    channel: str
    service_or_product: Optional[str]
    budget_amount: Optional[float]
    budget_currency: str
    total_score: int
    priority: str
    status: str
    requires_human_review: bool
    created_at: str


@router.post("", response_model=LeadIntakeResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(rate_limiter.check)])
async def create_lead(payload: LeadIntakeRequest, db: Session = Depends(get_db)) -> LeadIntakeResponse:
    lead_id = f"lead_{uuid.uuid4().hex[:10]}"
    now = datetime.now(timezone.utc)
    received_at = now.isoformat()
    customer_name = payload.customer_name or "Anonymous"

    # Step 1: AI Structured Extraction
    extracted = extract_lead_requirements(payload.raw_message)

    # Step 2: Explainable Lead Scoring
    qualification = score_lead(extracted)

    # Step 3: RAG Catalog Retrieval & Matching
    matches = match_catalog_items(payload.raw_message, extracted, top_k=2)

    # Step 4: Grounded AI Draft Reply Generation
    draft_reply = generate_grounded_reply(
        customer_name=customer_name,
        raw_message=payload.raw_message,
        extracted=extracted,
        qualification=qualification,
        matches=matches,
    )

    # Step 5: Determine Lifecycle Status (Human-in-the-loop Gate)
    lead_status = (
        LeadStatus.PENDING_APPROVAL
        if qualification.requires_human_review
        else LeadStatus.QUALIFIED
    )

    # Step 6: Trigger n8n Automation Pipeline
    webhook_result = await trigger_n8n_webhook(
        event_type="lead.qualified",
        payload={
            "lead_id": lead_id,
            "received_at": received_at,
            "customer_name": customer_name,
            "contact_info": payload.contact_info,
            "channel": payload.channel.value,
            "status": lead_status.value,
            "extracted": extracted.model_dump(),
            "qualification": qualification.model_dump(),
            "recommended_matches": [m.model_dump() for m in matches],
            "draft_reply": draft_reply,
        },
    )
    delivered = webhook_result.get("delivered", False)

    # Step 7: Persist Lead + Audit Trail to Database
    db_lead = Lead(
        id=lead_id,
        business_profile=settings.business_profile,
        customer_name=customer_name,
        contact_info=payload.contact_info,
        channel=payload.channel.value,
        raw_message=payload.raw_message,
        service_or_product=extracted.service_or_product,
        budget_amount=extracted.budget_amount,
        budget_currency=extracted.budget_currency or "USD",
        extracted_data=extracted.model_dump(),
        total_score=qualification.total_score,
        priority=qualification.priority.value,
        score_breakdown=qualification.breakdown,
        score_reasons=qualification.reasons,
        requires_human_review=qualification.requires_human_review,
        recommended_matches=[m.model_dump() for m in matches],
        draft_reply=draft_reply,
        status=lead_status.value,
        automation_triggered=delivered,
        created_at=now,
        updated_at=now,
    )
    db.add(db_lead)
    db.add(
        LeadAuditLog(
            lead_id=lead_id,
            action=f"created_and_scored:{lead_status.value}",
            actor="ai_agent",
            notes=f"Score={qualification.total_score}, Priority={qualification.priority.value}",
        )
    )
    db.commit()

    return LeadIntakeResponse(
        lead_id=lead_id,
        status=lead_status,
        received_at=received_at,
        customer_name=customer_name,
        channel=db_lead.channel,
        extracted=extracted,
        qualification=qualification,
        recommended_matches=matches,
        draft_reply=draft_reply,
        automation_triggered=delivered,
        message="Lead extracted, scored, matched, and persisted successfully."
    )


@router.get("", response_model=list[LeadSummaryResponse])
def list_leads(
    status_filter: Optional[LeadStatus] = Query(default=None, alias="status"),
    priority_filter: Optional[LeadPriority] = Query(default=None, alias="priority"),
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[LeadSummaryResponse]:
    query = db.query(Lead)
    if status_filter:
        query = query.filter(Lead.status == status_filter.value)
    if priority_filter:
        query = query.filter(Lead.priority == priority_filter.value)

    leads = query.order_by(Lead.created_at.desc()).limit(limit).all()
    return [
        LeadSummaryResponse(
            lead_id=item.id,
            customer_name=item.customer_name,
            contact_info=item.contact_info,
            channel=item.channel,
            service_or_product=item.service_or_product,
            budget_amount=item.budget_amount,
            budget_currency=item.budget_currency,
            total_score=item.total_score,
            priority=item.priority,
            status=item.status,
            requires_human_review=item.requires_human_review,
            created_at=item.created_at.isoformat(),
        )
        for item in leads
    ]


@router.get("/{lead_id}")
def get_lead_detail(lead_id: str, db: Session = Depends(get_db)) -> dict:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")

    return {
        "lead_id": lead.id,
        "business_profile": lead.business_profile,
        "customer_name": lead.customer_name,
        "contact_info": lead.contact_info,
        "channel": lead.channel,
        "raw_message": lead.raw_message,
        "extracted_data": lead.extracted_data,
        "total_score": lead.total_score,
        "priority": lead.priority,
        "score_breakdown": lead.score_breakdown,
        "score_reasons": lead.score_reasons,
        "requires_human_review": lead.requires_human_review,
        "recommended_matches": lead.recommended_matches,
        "draft_reply": lead.draft_reply,
        "status": lead.status,
        "automation_triggered": lead.automation_triggered,
        "created_at": lead.created_at.isoformat(),
        "audit_logs": [
            {
                "id": log.id,
                "action": log.action,
                "actor": log.actor,
                "notes": log.notes,
                "created_at": log.created_at.isoformat(),
            }
            for log in lead.audit_logs
        ],
    }


@router.patch("/{lead_id}/status")
async def update_lead_status(
    lead_id: str,
    payload: LeadStatusUpdateRequest,
    db: Session = Depends(get_db),
) -> dict:
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found.")

    old_status = lead.status
    lead.status = payload.status.value
    lead.requires_human_review = False
    lead.updated_at = datetime.now(timezone.utc)

    db.add(
        LeadAuditLog(
            lead_id=lead.id,
            action=f"status_changed:{old_status}->{payload.status.value}",
            actor=payload.actor,
            notes=payload.notes,
        )
    )
    db.commit()

    webhook_result = await trigger_n8n_webhook(
        event_type=f"lead.{payload.status.value}",
        payload={
            "lead_id": lead.id,
            "customer_name": lead.customer_name,
            "contact_info": lead.contact_info,
            "status": lead.status,
            "draft_reply": lead.draft_reply,
            "approved_by": payload.actor,
            "notes": payload.notes,
        },
    )

    return {
        "lead_id": lead.id,
        "old_status": old_status,
        "new_status": lead.status,
        "automation_triggered": webhook_result.get("delivered", False),
    }
