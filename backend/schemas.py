from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class LeadChannel(str, Enum):
    WEB_FORM = "web_form"
    WHATSAPP = "whatsapp"
    API = "api"
    EMAIL = "email"


class LeadStatus(str, Enum):
    NEW = "new"
    QUALIFIED = "qualified"
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"


class LeadPriority(str, Enum):
    HOT = "hot"
    WARM = "warm"
    COLD = "cold"
    ESCALATED = "escalated"


class LeadIntakeRequest(BaseModel):
    """Schema validating raw incoming customer inquiries."""
    customer_name: Optional[str] = Field(default="Anonymous", max_length=100)
    contact_info: str = Field(..., min_length=5, max_length=120, description="Email, phone, or WhatsApp handle")
    channel: LeadChannel = Field(default=LeadChannel.WEB_FORM)
    raw_message: str = Field(..., min_length=10, max_length=1500, description="The customer's inquiry text")

    @field_validator("raw_message")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 10:
            raise ValueError("Inquiry message must contain at least 10 meaningful characters.")
        return cleaned


class ExtractedLeadRequirements(BaseModel):
    """Structured fields the AI extracts from any customer inquiry."""
    service_or_product: Optional[str] = Field(None, description="What the customer is looking for")
    budget_amount: Optional[float] = Field(None, ge=0, description="Numeric budget if mentioned")
    budget_currency: Optional[str] = Field(default="USD", max_length=10)
    location: Optional[str] = Field(None, description="City, area, or region preference")
    timeline_or_urgency: Optional[str] = Field(None, description="When they need the service/product")
    key_requirements: list[str] = Field(default_factory=list, description="Specific features or constraints")
    preferred_contact_method: Optional[str] = Field(None, description="WhatsApp, Email, Call, etc.")
    intent_clarity: str = Field(default="medium", description="high, medium, or low")
    requires_human_escalation: bool = Field(default=False, description="True if complaint, edge case, or high risk")


class LeadScoreResult(BaseModel):
    """Explainable qualification score and breakdown."""
    total_score: int = Field(..., ge=0, le=100)
    priority: LeadPriority
    breakdown: dict[str, int]
    reasons: list[str]
    requires_human_review: bool = False
