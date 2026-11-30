import time
from collections import defaultdict
from fastapi import HTTPException, Request, status
from backend.config import settings


class SimpleRateLimiter:
    """In-memory per-IP rate limiter to protect API and LLM usage."""

    def __init__(self, max_requests_per_minute: int):
        self.max_requests = max_requests_per_minute
        self.requests: dict[str, list[float]] = defaultdict(list)

    def check(self, request: Request) -> None:
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        window_start = now - 60.0

        recent = [ts for ts in self.requests[client_ip] if ts > window_start]
        if len(recent) >= self.max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded ({self.max_requests} requests/minute). Please try again shortly."
            )

        recent.append(now)
        self.requests[client_ip] = recent


rate_limiter = SimpleRateLimiter(max_requests_per_minute=settings.rate_limit_per_minute)
