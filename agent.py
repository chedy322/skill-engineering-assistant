from google import genai
from google.genai import types
from models import ToolSpec
import os


class LLM:
    def __init__(self, model: str = "gemini-3.5-flash-lite"):
        self.model = model
        self._client = None

    def init_client(self):
        if self._client is None:
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY environment variable is not set.")
            self._client = genai.Client(api_key=api_key)
        return self._client

    def chat(
        self,
        messages: list[types.Content],
        tools: list[ToolSpec] | None = None,
        system_instruction: str | None = None,
    ) -> types.GenerateContentResponse:
        config = types.GenerateContentConfig(tools=[
            types.Tool(
                function_declarations=[
                    types.FunctionDeclaration(
                        name=tool.name,
                        description=tool.description,
                        parameters=tool.parameters,
                    )
                    for tool in tools
                ]
            )
        ] if tools else None, system_instruction=system_instruction)

        try:
            self.init_client()
            return self._client.models.generate_content(
                model=self.model,
                contents=messages,
                config=config,
            )
        except Exception as e:
            print(f"Error occurred while generating content: {e}")
            raise

