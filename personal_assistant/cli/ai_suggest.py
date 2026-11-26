"""Suggesting commands for free text with an AI agent installed on the computer.

The agent is the Claude Code CLI (`claude -p <prompt>`, no tools) or, when it
is not installed, the Codex CLI (`codex exec <prompt>`, read-only sandbox).
The instructions it gets are in prompts/suggest_command.md.

Off by default, because the typed line is sent to an external service: set the
environment variable PERSONAL_ASSISTANT_AI=1 to turn it on. The assistant only
shows the suggestions; it never runs them.
"""

import os
import shutil
import subprocess
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from personal_assistant.cli.base import Command

AI_VARIABLE = "PERSONAL_ASSISTANT_AI"
TIMEOUT_SECONDS = 20
MAX_SUGGESTIONS = 3
PROMPT_FILE = Path(__file__).with_name("prompts") / "suggest_command.md"
# Characters a model may put before a command line: bullets, numbers, quotes.
LEADING_NOISE = "-*•0123456789.) `\"'"


@dataclass(frozen=True)
class Agent:
    """A command-line AI agent: its name and the command that takes a prompt last."""

    name: str
    argv: tuple[str, ...]


# In the order of preference. The agent only has to answer with text, so it gets
# no tools: claude runs with all built-in tools off (`--tools` takes several
# values, so it goes before `-p`); codex runs read-only and keeps no session.
# For codex, `-p` selects a profile, so `exec` is used.
AGENTS = (
    Agent("claude", ("claude", "--tools", "", "-p")),
    Agent("codex", ("codex", "exec", "--sandbox", "read-only", "--ephemeral",
                    "--skip-git-repo-check")),
)

Runner = Callable[[list[str], int], str]


def enabled() -> bool:
    return os.environ.get(AI_VARIABLE) == "1"


def find_agent() -> Agent | None:
    """Return the first installed agent with the full path to its program, or None."""
    for agent in AGENTS:
        path = shutil.which(agent.argv[0])
        if path:
            return Agent(agent.name, (path, *agent.argv[1:]))
    return None


def build_prompt(text: str, commands: Iterable[Command]) -> str:
    listing = "\n".join(f"- {command.usage} — {command.help}" for command in commands)
    template = PROMPT_FILE.read_text(encoding="utf-8")
    # The user's text goes in last, so braces in it are never taken for a placeholder.
    return template.replace("{commands}", listing).replace("{text}", text)


def run_agent(argv: list[str], timeout: int) -> str:
    """Run the agent without a shell and return what it printed."""
    completed = subprocess.run(argv, capture_output=True, text=True, timeout=timeout,
                               stdin=subprocess.DEVNULL, check=True)
    return completed.stdout


def parse_suggestions(output: str, names: set[str]) -> list[str]:
    """Return up to MAX_SUGGESTIONS lines of ``output`` that start with a known command."""
    suggestions: list[str] = []
    for raw in output.splitlines():
        line = raw.strip().lstrip(LEADING_NOISE).rstrip("`").strip()
        if not line or line.split()[0].lower() not in names or line in suggestions:
            continue
        suggestions.append(line)
        if len(suggestions) == MAX_SUGGESTIONS:
            break
    return suggestions


def suggest_with_ai(text: str, commands: Iterable[Command], agent: Agent | None = None,
                    runner: Runner | None = None) -> list[str]:
    """Ask the agent which commands fit ``text``; [] when off, absent or on any failure."""
    if not enabled():
        return []
    agent = agent or find_agent()
    if agent is None:
        return []
    runner = runner or run_agent
    commands = list(commands)
    try:
        output = runner([*agent.argv, build_prompt(text, commands)], TIMEOUT_SECONDS)
    except (OSError, subprocess.SubprocessError):
        return []
    return parse_suggestions(output, {command.name for command in commands})
