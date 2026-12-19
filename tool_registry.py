

from models import ToolSpec
from skill_registry import SkillRegistry


def get_skill_tools(registry: SkillRegistry) -> list[ToolSpec]:
    return [
        ToolSpec(
            name="load_skill",
            description="Load the full instructions for a matching skill.",
            parameters={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "enum": registry.names,  
                    }
                },
                "required": ["name"]
            }
        ),
        ToolSpec(
            name="read_skill_file",
            description="Read a reference or template file inside an active skill.",
            parameters={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "enum": registry.names},
                    "relative_path": {"type": "string"},
                },
                "required": ["name", "relative_path"],
            }
        )
    ]
