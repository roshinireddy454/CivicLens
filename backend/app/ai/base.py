from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AIAnalysisResult:
    category: str
    severity: str
    confidence: float
    summary: str


class AIService(ABC):
    @abstractmethod
    def analyze_image(self, image_bytes: bytes, description: str) -> AIAnalysisResult:
        """Analyze a civic issue photo and return a structured classification."""
