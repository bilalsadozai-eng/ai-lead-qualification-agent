from datetime import datetime, timezone
from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database.session import Base


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, index=True)
    business_profile: Mapped[str] = mapped_column(String(64), default="general_service", index=True)
    customer_name: Mapped[str] = mapped_column(String(120), default="Anonymous")
    contact_info: Mapped[str] = mapped_column(String(150), index=True)
    channel: Mapped[str] = mapped_column(String(32), default="web_form")
    raw_message: Mapped[str] = mapped_column(Text)

    # AI Extraction, Scoring & RAG Outputs
    service_or_product: Mapped[str | None] = mapped_column(String(200), nullable=True)
    budget_amount: Mapped[float | None] = mapped_column(Float, nullable=True)
    budget_currency: Mapped[str] = mapped_column(String(10), default="USD")
    extracted_data: Mapped[dict] = mapped_column(JSON, default=dict)

    total_score: Mapped[int] = mapped_column(Integer, default=0, index=True)
    priority: Mapped[str] = mapped_column(String(20), default="cold", index=True)
    score_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)
    score_reasons: Mapped[list] = mapped_column(JSON, default=list)
    requires_human_review: Mapped[bool] = mapped_column(Boolean, default=False)

    recommended_matches: Mapped[list] = mapped_column(JSON, default=list)
    draft_reply: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Lifecycle Status & Timestamps
    status: Mapped[str] = mapped_column(String(32), default="new", index=True)
    automation_triggered: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    audit_logs: Mapped[list["LeadAuditLog"]] = relationship(
        back_populates="lead", cascade="all, delete-orphan"
    )


class LeadAuditLog(Base):
    __tablename__ = "lead_audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lead_id: Mapped[str] = mapped_column(ForeignKey("leads.id", ondelete="CASCADE"), index=True)
    action: Mapped[str] = mapped_column(String(64))
    actor: Mapped[str] = mapped_column(String(64), default="system")
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    lead: Mapped["Lead"] = relationship(back_populates="audit_logs")
