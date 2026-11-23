from app.models.civic_issue import IssueCategory, IssueStatus
from app.services import ai_triage_service as ai_triage_module
from app.services.ai_triage_service import AITriageService


class RaisingAIService:
    def analyze_image(self, image_bytes, description):
        raise RuntimeError("Simulated AI provider outage")


def test_ai_failure_falls_back_to_needs_review_instead_of_raising(db_session, monkeypatch):
    monkeypatch.setattr(ai_triage_module, "get_ai_service", lambda: RaisingAIService())

    service = AITriageService(db_session)
    result = service.analyze(image_bytes=b"not-a-real-image", description="test", category=IssueCategory.POTHOLE)

    # The AI failure must never propagate up — it always degrades to human review,
    # so issue submission itself is never blocked by an AI outage.
    assert result.status == IssueStatus.NEEDS_REVIEW
    assert result.severity is None
    assert result.priority is None
    assert result.department_id is None
    assert result.ai_confidence == 0.0
