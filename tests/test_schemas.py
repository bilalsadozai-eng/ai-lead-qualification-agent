import pytest
from pydantic import ValidationError
from backend.config import settings
from backend.schemas import LeadIntakeRequest, LeadChannel


def test_settings_loaded():
    assert settings.max_inquiry_length == 1500


def test_valid_lead_intake():
    lead = LeadIntakeRequest(
        customer_name="Ali Raza",
        contact_info="+923001234567",
        channel=LeadChannel.WHATSAPP,
        raw_message="Looking for a custom AI automation workflow for our clinic under ,500 next month."
    )
    assert lead.customer_name == "Ali Raza"
    assert lead.channel == LeadChannel.WHATSAPP


def test_rejects_too_short_message():
    with pytest.raises(ValidationError):
        LeadIntakeRequest(
            contact_info="test@example.com",
            raw_message="   hi   "
        )
