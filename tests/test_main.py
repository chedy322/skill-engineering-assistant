import unittest
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
from unittest.mock import patch

import main


class MainCommandTests(unittest.TestCase):
    def setUp(self):
        self.registry = SimpleNamespace(
            names=["example-skill"],
            skills={
                "example-skill": SimpleNamespace(
                    description="An example skill."
                )
            },
            build_indexes=lambda: "Available skills",
        )
        self.llm = SimpleNamespace(chat=unittest.mock.Mock())

    def run_main(self, inputs):
        with (
            patch.object(main, "SkillRegistry", return_value=self.registry),
            patch.object(main, "get_skill_tools", return_value=[]),
            patch.object(main, "LLM", return_value=self.llm),
            patch("builtins.input", side_effect=inputs),
        ):
            output = StringIO()
            with redirect_stdout(output):
                main.main()
        return output.getvalue()

    def test_help_lists_builtin_commands_and_available_skills(self):
        output = self.run_main(["/help", "/exit"])

        self.assertIn("/help", output)
        self.assertIn("/exit", output)
        self.assertIn("/example-skill  An example skill.", output)
        self.llm.chat.assert_not_called()

    def test_exit_returns_without_calling_model(self):
        self.run_main(["/exit"])

        self.llm.chat.assert_not_called()


if __name__ == "__main__":
    unittest.main()
