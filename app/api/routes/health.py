from fastapi import APIRouter

from app.config import settings
from app.schemas.api import HealthResponse
from app.services.ai_service import resolve_provider

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    provider_name, _ = resolve_provider()
    return HealthResponse(status="ok", app=settings.APP_NAME, ai_provider=provider_name)
