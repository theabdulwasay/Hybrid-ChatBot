"""
Simple in-memory, per-client sliding-window rate limiter.

For a single-process deployment this needs no external dependency
(Redis, etc.). For multi-worker/multi-instance production deployments,
swap this out for a shared store (Redis) behind the same interface.
"""
import time
from collections import defaultdict, deque

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config import settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self._hits: dict[str, deque] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        client_id = request.client.host if request.client else "unknown"
        now = time.time()
        window = settings.RATE_LIMIT_WINDOW_SECONDS
        limit = settings.RATE_LIMIT_REQUESTS

        hits = self._hits[client_id]
        while hits and now - hits[0] > window:
            hits.popleft()

        if len(hits) >= limit:
            return JSONResponse(
                status_code=429,
                content={"detail": f"Rate limit exceeded: {limit} requests per {window}s."},
            )

        hits.append(now)
        return await call_next(request)
