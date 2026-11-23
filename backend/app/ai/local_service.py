from app.ai.base import AIAnalysisResult, AIService


class LocalVisionService(AIService):
    """Deterministic, no-dependency fallback used when no AI provider is configured
    or the configured provider fails. Confidence is always 0 so the issue is routed
    to human review instead of being silently misclassified.
    """

    def analyze_image(self, image_bytes: bytes, description: str) -> AIAnalysisResult:
        return AIAnalysisResult(
            category="OTHER",
            severity="MEDIUM",
            confidence=0.0,
            summary="Automated analysis is unavailable right now; this report has been queued for human review.",
        )
