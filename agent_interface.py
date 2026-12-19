

from typing import Protocol

from google.genai import types
from models import ToolSpec


class LLMInterface(Protocol):
    def chat(
        self,
        messages: list[types.Content],
        tools: list[ToolSpec] | None = None,
        system_instruction: str | None = None,
    ) -> types.GenerateContentResponse:
        ...