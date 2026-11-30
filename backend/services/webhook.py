import asyncio
import logging
from typing import Any
import httpx
from backend.config import settings

logger = logging.getLogger(__name__)


async def trigger_n8n_webhook(event_type: str, payload: dict[str, Any]) -> dict[str, Any]:
    """
    Sends an event payload to n8n with automatic retry logic.
    Never crashes the main API request if n8n is unreachable.
    """
    if not settings.n8n_webhook_enabled or not settings.n8n_webhook_url:
        return {"delivered": False, "reason": "webhook_disabled"}

    body = {
        "event": event_type,
        "business_profile": settings.business_profile,
        "data": payload,
    }

    last_error = "unknown_error"
    for attempt in range(1, settings.n8n_max_retries + 1):
        try:
            async with httpx.AsyncClient(timeout=settings.n8n_timeout_seconds) as client:
                response = await client.post(settings.n8n_webhook_url, json=body)
                response.raise_for_status()
                logger.info("n8n webhook delivered on attempt %d", attempt)
                return {"delivered": True, "attempt": attempt, "status_code": response.status_code}
        except Exception as exc:
            last_error = str(exc)
            logger.warning("n8n webhook attempt %d/%d failed: %s", attempt, settings.n8n_max_retries, last_error)
            if attempt < settings.n8n_max_retries:
                await asyncio.sleep(0.5 * attempt)

    return {"delivered": False, "attempts": settings.n8n_max_retries, "error": last_error}
