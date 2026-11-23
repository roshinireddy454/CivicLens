from pydantic import BaseModel


class AIAnalyzeResponse(BaseModel):
    category: str
    severity: str
    confidence: float
    summary: str
    needs_review: bool
