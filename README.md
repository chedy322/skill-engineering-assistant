# Skill Training Assistant

A small command-line engineering assistant built with Google's Gemini API. It discovers local skills from the `skills/` directory, makes their descriptions available to the model, and can load a skill's instructions and reference files when they are relevant to a request.

## Features

- Interactive command-line conversation with Gemini.
- Discovers skills from `skills/<skill-name>/SKILL.md`.
- Supports explicitly activating a skill with a slash command such as `/pr-writer`.
- Provides `/help` to list built-in commands and available skills, and `/exit` to leave the assistant cleanly.
- Exposes `load_skill` and `read_skill_file` function tools so the model can load skill instructions and supporting files as needed.
- Keeps the conversation history for the duration of the CLI process.

## Requirements

- Python 3.12 or newer.
- A Google Gemini API key with access to the configured model.
- [uv](https://docs.astral.sh/uv/) is recommended because this repository includes `uv.lock`.

The project currently configures `gemini-3.5-flash-lite` in `main.py` and uses the same model as the default in `agent.py`. Model availability can depend on your API account. If Google reports that the model is unavailable, choose a model enabled for your account and update both locations.

## Setup

Run these commands from the repository root.

### Install dependencies with uv

```shell
uv sync
```

### Configure the API key

Create a `.env` file in the repository root:

```dotenv
GEMINI_API_KEY=replace_with_your_gemini_api_key
```

Keep the real key private. Do not commit `.env` or paste an API key into source files.

### Start the assistant

```shell
uv run python main.py
```

The program prompts with `User:`. Enter a request and press Enter. The assistant continues prompting until you stop the process (for example, with Ctrl+C).

### Built-in commands

- `/help` lists the built-in commands and skills available in the current run.
- `/exit` exits the assistant cleanly.

## Using skills

Skills are directories under `skills/`. To explicitly activate a skill, enter its registered name after `/`. For example:

```text
User: /pr-writer Draft a pull request description for the changes in my branch.
```

The skill's instructions are added to the assistant's system prompt, and the text after the skill name is sent as the request. Skill names are read from the `name` field in each skill's `SKILL.md` front matter; the directory name alone does not determine the command.

The assistant can also call these function tools during a conversation:

- `load_skill(name)` loads the full instructions from that skill's `SKILL.md`.
- `read_skill_file(name, relative_path)` reads a file within the selected skill directory, such as a template under `references/`.

The current example skill, `pr-writer`, is for drafting or reviewing pull request descriptions. Its instructions direct the assistant to use `references/template.md`.

## Adding a skill

1. Create a directory inside `skills/`.
2. Add a `SKILL.md` file with YAML front matter containing `name` and `description`.
3. Add the skill instructions after the front matter.
4. Put optional supporting material (templates, examples, or references) in the skill directory.
5. Restart the assistant so the registry discovers the new skill.

Example:

```text
skills/
└── my-skill/
    ├── SKILL.md
    └── references/
        └── example.md
```

Example `SKILL.md`:

```markdown
---
name: my-skill
description: Use when a request matches this skill.
---

# Instructions

Describe the task-specific guidance here.
```

Keep `name` unique across the skills in `skills/`. The `description` is included in the skill index shown to the model and should clearly describe when the skill applies. Supporting files are addressed with paths relative to that skill's directory, for example `references/example.md`.

## Project structure

```text
.
├── agent.py                 # Gemini client and generate_content call
├── agent_interface.py       # Protocol for the LLM wrapper
├── main.py                  # CLI, prompt setup, and function-call loop
├── models.py                # ToolSpec data model
├── skill_registry.py        # Discovers skills and reads skill files
├── tool_registry.py         # Defines skill-related function tools
└── skills/
    └── pr-writer/
        ├── SKILL.md
        └── references/
            └── template.md
```

### Request flow

1. `main.py` loads `.env`, discovers skills, builds the skill index, and creates the function-tool specifications.
2. The CLI sends conversation content, the system instruction, and tool declarations to `LLM.chat`.
3. `agent.py` creates the Gemini client using `GEMINI_API_KEY` and calls the configured model.
4. If Gemini requests a function call, `main.py` dispatches it to `SkillRegistry`, adds the result to the conversation, and asks Gemini to continue.
5. When Gemini returns a regular text response, the CLI prints it and waits for another user request.

## Troubleshooting

### `GEMINI_API_KEY environment variable is not set`

Check that `.env` is in the repository root and contains a non-empty `GEMINI_API_KEY` assignment. The application loads this file when `main.py` starts.

### Gemini returns `404 NOT_FOUND` for the model

The configured model may not be enabled for your account or may no longer be offered to new users. Select a model available to your API key and update the model in both `main.py` and the default in `agent.py`.

### A skill is not listed or `/skill-name` is not recognized

Confirm that the skill is under `skills/`, has a `SKILL.md` file, and that its YAML front matter includes a `name` and `description`. Restart the process after adding or renaming a skill.

### A skill reference file cannot be read

Confirm that the requested file exists inside that skill's directory and that `relative_path` is relative to the skill directory. For example, use `references/template.md`, not an absolute path.

## Configuration and dependencies

Python package requirements are declared in `pyproject.toml`; `uv.lock` records the resolved environment used by uv. The minimum supported Python version is 3.12. The Gemini model identifier is currently set in `main.py` and as the constructor default in `agent.py`.