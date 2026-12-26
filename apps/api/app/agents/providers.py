from functools import lru_cache
from typing import Protocol

from app.core.config import settings


class NotConfigured(Exception):
    pass


class Model(Protocol):
    def ask(self, instructions: str, message: str) -> str: ...


class Gemini:
    def __init__(self, api_key: str, model: str):
        from google import genai

        self.client = genai.Client(api_key=api_key)
        self.model = model

    def ask(self, instructions: str, message: str) -> str:
        from google.genai import types

        response = self.client.models.generate_content(
            model=self.model,
            contents=message,
            config=types.GenerateContentConfig(system_instruction=instructions, temperature=0),
        )
        return (response.text or "").strip()


@lru_cache
def get_model() -> Model:
    key = settings.gemini_api_key.get_secret_value()
    if not key:
        raise NotConfigured
    return Gemini(key, settings.gemini_model)
