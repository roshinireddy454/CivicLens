from functools import lru_cache

from app.ai.base import AIService
from app.ai.local_service import LocalVisionService
from app.config.settings import get_settings


@lru_cache
def get_ai_service() -> AIService:
    """Factory that returns the configured AI provider. Falls back to the local
    (no-dependency) service when no provider/API key is configured, so the rest
    of the app only ever depends on the AIService interface.
    """
    settings = get_settings()

    if settings.ai_provider == "gemini" and settings.gemini_api_key:
        from app.ai.gemini_service import GeminiVisionService

        return GeminiVisionService(api_key=settings.gemini_api_key)

    return LocalVisionService()
