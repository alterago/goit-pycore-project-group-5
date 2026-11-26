"""The skill an AI agent uses to work with the assistant matches the assistant."""

import re
import shlex
from pathlib import Path

from personal_assistant.cli import app
from personal_assistant.cli.registry import COMMANDS

ROOT = Path(__file__).resolve().parent.parent
CLAUDE_SKILL = ROOT / ".claude" / "skills" / "personal-assistant" / "SKILL.md"
CODEX_SKILL = ROOT / ".agents" / "skills" / "personal-assistant" / "SKILL.md"
CLAUDE_COMMANDS = ROOT / ".claude" / "commands"
GENERAL = {"hello", "help"}  # not needed in the -c mode


def test_the_skill_lists_every_command_as_the_assistant_shows_it():
    text = CLAUDE_SKILL.read_text(encoding="utf-8")
    missing = [c.usage for c in COMMANDS.values() if c.name not in GENERAL
               and f"`{c.usage}` | {c.help}" not in text]
    assert missing == []


def test_claude_and_codex_get_the_same_skill():
    assert CLAUDE_SKILL.read_bytes() == CODEX_SKILL.read_bytes()


def test_the_skill_examples_run(capsys):
    text = CLAUDE_SKILL.read_text(encoding="utf-8")
    lines = re.findall(r"^python -m personal_assistant (.+)$", text, flags=re.M)
    examples = [line for line in lines if "<" not in line]  # not the template line
    assert len(examples) >= 4
    for example in examples:
        argv = shlex.split(example)
        assert app.main(argv) == 0, (example, capsys.readouterr().out)


def test_claude_commands_use_only_the_assistant():
    for path in sorted(CLAUDE_COMMANDS.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        assert "allowed-tools: Bash(python -m personal_assistant:*)" in text, path.name
        assert "personal-assistant skill" in text, path.name
