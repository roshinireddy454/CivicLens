"""One-off diagnostic: lists Gemini models available to your API key that support
image + text generation. Run with: python check_models.py
"""

import google.generativeai as genai

from app.config.settings import get_settings

settings = get_settings()
genai.configure(api_key=settings.gemini_api_key)

print("Models supporting generateContent:\n")
for model in genai.list_models():
    if "generateContent" in model.supported_generation_methods:
        print(f"- {model.name}")
