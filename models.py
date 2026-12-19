from dataclasses import dataclass

@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    parameters: dict  # Standard JSON Schema (lowercase types)
