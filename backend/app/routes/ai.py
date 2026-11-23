import logging

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.ai import get_ai_service
from app.ai.local_service import LocalVisionService
from app.config.settings import get_settings
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.ai import AIAnalyzeResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/ai", tags=["ai"])


@router.post("/analyze-image", response_model=AIAnalyzeResponse)
async def analyze_image(
    image: UploadFile = File(...),
    description: str = Form(default=""),
    current_user: User = Depends(get_current_user),
) -> AIAnalyzeResponse:
    """Preview the AI classification for a photo before the citizen confirms and submits."""
    settings = get_settings()
    image_bytes = await image.read()

    try:
        result = get_ai_service().analyze_image(image_bytes, description)
    except Exception:
        logger.exception("AI provider failed; falling back to local review queue.")
        result = LocalVisionService().analyze_image(image_bytes, description)

    return AIAnalyzeResponse(
        category=result.category,
        severity=result.severity,
        confidence=result.confidence,
        summary=result.summary,
        needs_review=result.confidence < settings.ai_confidence_threshold,
    )
