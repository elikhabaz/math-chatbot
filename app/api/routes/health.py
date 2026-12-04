from fastapi import APIRouter
import httpx

from app.config import settings
from app.schemas.api import HealthResponse
from app.services.ai_service import resolve_provider

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    provider_name, _ = resolve_provider()
    return HealthResponse(status="ok", app=settings.APP_NAME, ai_provider=provider_name)


@router.get("/api/ai/status")
async def ai_status() -> dict:
    provider, _ = resolve_provider()
    result = {"provider": provider, "model": None, "ready": False}
    if provider == "ollama":
        result["model"] = settings.OLLAMA_MODEL
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(settings.OLLAMA_BASE_URL.rstrip("/").removesuffix("/v1") + "/api/tags")
                response.raise_for_status()
                result["ready"] = any(model["name"] == settings.OLLAMA_MODEL for model in response.json()["models"])
        except (httpx.HTTPError, KeyError, ValueError):
            pass
    elif provider == "openai":
        result["model"] = settings.OPENAI_MODEL
        # A configured key is not proof of a working API connection.
    return result
