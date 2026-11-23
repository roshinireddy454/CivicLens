import json

import google.generativeai as genai

from app.ai.base import AIAnalysisResult, AIService

VALID_CATEGORIES = [
    "POTHOLE",
    "ROAD_DAMAGE",
    "BROKEN_STREETLIGHT",
    "GARBAGE",
    "OVERFLOWING_BIN",
    "WATER_LEAK",
    "BLOCKED_DRAIN",
    "DAMAGED_PUBLIC_INFRASTRUCTURE",
    "OTHER",
]
VALID_SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

PROMPT_TEMPLATE = """You are an AI system that triages civic infrastructure complaints from citizen-submitted photos.

Analyze the attached photo and the citizen's description below, then respond with ONLY a single JSON object
(no markdown, no extra text) matching exactly this schema:

{{
  "category": one of {categories},
  "severity": one of {severities},
  "confidence": a number between 0 and 1, your confidence in the category classification,
  "summary": a concise one or two sentence explanation, written for a citizen, of why you chose this severity
}}

Citizen's description: "{description}"
"""


class GeminiVisionService(AIService):
    def __init__(self, api_key: str, model_name: str = "gemini-3.6-flash"):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)

    def analyze_image(self, image_bytes: bytes, description: str) -> AIAnalysisResult:
        prompt = PROMPT_TEMPLATE.format(
            categories=VALID_CATEGORIES,
            severities=VALID_SEVERITIES,
            description=description or "(no description provided)",
        )

        response = self.model.generate_content(
            [{"mime_type": "image/jpeg", "data": image_bytes}, prompt]
        )

        data = _parse_json_response(response.text)

        category = data.get("category", "OTHER")
        if category not in VALID_CATEGORIES:
            category = "OTHER"

        severity = data.get("severity", "MEDIUM")
        if severity not in VALID_SEVERITIES:
            severity = "MEDIUM"

        confidence = max(0.0, min(1.0, float(data.get("confidence", 0.0))))
        summary = str(data.get("summary", "")).strip() or "AI analysis completed."

        return AIAnalysisResult(category=category, severity=severity, confidence=confidence, summary=summary)


def _parse_json_response(raw_text: str) -> dict:
    text = raw_text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    return json.loads(text.strip())
