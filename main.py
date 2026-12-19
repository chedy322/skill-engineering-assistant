
from agent import LLM
from agent_interface import LLMInterface
from skill_registry import SkillRegistry
from tool_registry import get_skill_tools

from    pathlib import Path
import dotenv
from google.genai import types

dotenv.load_dotenv()  # Load environment variables from .env file


def _print_help(registry: SkillRegistry) -> None:
    print("Built-in commands:")
    print("  /help  List built-in commands and available skills")
    print("  /exit  Exit the assistant")
    print("Available skills:")
    for skill_name in registry.names:
        skill = registry.skills[skill_name]
        print(f"  /{skill_name}  {skill.description}")


def main():
    # Load the skill registry
    skills_root = Path("./skills")
    registry = SkillRegistry(skills_root)
    # Load the indexes
    indexes = registry.build_indexes()
    tools=get_skill_tools(registry)

    system_prompt = f"""
You are a helpful engineering assistant.

{indexes}
"""
    llm: LLMInterface = LLM(model="gemini-3.5-flash-lite")
    messages: list[types.Content] = []
    while True:
        user_input = input("User: ").strip()
        
        if user_input.startswith("/"):
            cmd, *rest = user_input[1:].split(" ", 1)
            if cmd == "help":
                _print_help(registry)
                continue
            if cmd == "exit":
                break
            if cmd in registry.names:
                system_prompt += f"[Active Skill: {cmd}]\n{registry.load_body(cmd)}"
            user_input = rest[0] if rest else ""
        messages.append(types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_input)],
        ))

        while True:
            response = llm.chat(
                messages=messages,
                tools=tools,
                system_instruction=system_prompt,
            )
            function_calls = response.function_calls or []
            if response.candidates and response.candidates[0].content:
                messages.append(response.candidates[0].content)
            elif function_calls:
                raise RuntimeError("Gemini returned function calls without response content.")

            if not function_calls:
                print(response.text or "")
                break

            for call in function_calls:
                if call.name == "load_skill":
                    skill_name = call.args["name"]
                    result = registry.load_body(skill_name)
                elif call.name == "read_skill_file":
                    result = registry.get_skill_resources(call.args["name"], call.args["relative_path"])
                else:
                    raise ValueError(f"Unknown tool requested by model: {call.name}")

                messages.append(types.Content(
                    role="user",
                    parts=[types.Part.from_function_response(
                        name=call.name,
                        response={"result": result},
                        id=call.id,
                    )],
                ))


if __name__ == "__main__":
    main()

    