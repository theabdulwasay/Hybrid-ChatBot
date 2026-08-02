"""
Lightweight API-key authentication.

Disabled by default for easy local development (REQUIRE_API_KEY=false).
Enable it in production by setting REQUIRE_API_KEY=true and API_KEY=<secret>
in the environment — write endpoints will then require an `X-API-Key` header.
"""
from fastapi import Header, HTTPException, status

from app.config import settings


async def verify_api_key(x_api_key: str | None = Header(default=None)) -> None:
    if not settings.REQUIRE_API_KEY:
        return
    if not settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="REQUIRE_API_KEY is enabled but no API_KEY is configured on the server.",
        )
    if x_api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key.",
        )
