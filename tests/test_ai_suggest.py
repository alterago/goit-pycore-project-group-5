"""AI suggestions for free text. No real claude or codex is run: a fake runner answers."""

import subprocess

import pytest

from personal_assistant.cli import ai_suggest, app
from personal_assistant.cli.ai_suggest import (AI_VARIABLE, Agent, build_prompt, find_agent,
                                               parse_suggestions, suggest_with_ai)
from personal_assistant.cli.registry import COMMANDS

CLAUDE = Agent("claude", ("/bin/claude", "-p"))
NAMES = set(COMMANDS)


class FakeRunner:
    """Records the command it was given and answers with ``output`` or raises ``error``."""

    def __init__(self, output="", error=None):
        self.output, self.error, self.calls = output, error, []

    def __call__(self, argv, timeout):
        self.calls.append((argv, timeout))
        if self.error:
            raise self.error
        return self.output


@pytest.fixture
def ai_on(monkeypatch):
    monkeypatch.setenv(AI_VARIABLE, "1")


def test_off_by_default_and_nothing_is_run():
    runner = FakeRunner("notes")
    assert suggest_with_ai("show my notes", COMMANDS.values(), CLAUDE, runner) == []
    assert runner.calls == []


def test_claude_is_called_with_p_and_the_prompt(ai_on):
    runner = FakeRunner("notes\n")
    assert suggest_with_ai("show my notes", COMMANDS.values(), CLAUDE, runner) == ["notes"]
    (argv, timeout), = runner.calls
    assert argv[:2] == ["/bin/claude", "-p"]
    assert "show my notes" in argv[2] and "add-note <text>" in argv[2]
    assert timeout == ai_suggest.TIMEOUT_SECONDS


@pytest.mark.parametrize("installed, expected", [
    # No tools for claude; codex read-only and without a saved session.
    ({"claude", "codex"}, ("claude", ("/usr/bin/claude", "--tools", "", "-p"))),
    ({"codex"}, ("codex", ("/usr/bin/codex", "exec", "--sandbox", "read-only", "--ephemeral",
                           "--skip-git-repo-check"))),
    (set(), None),
])
def test_find_agent_prefers_claude_then_codex(monkeypatch, installed, expected):
    monkeypatch.setattr(ai_suggest.shutil, "which",
                        lambda name: f"/usr/bin/{name}" if name in installed else None)
    agent = find_agent()
    if expected is None:
        assert agent is None
    else:
        assert (agent.name, agent.argv) == expected


def test_no_agent_installed_gives_nothing(ai_on, monkeypatch):
    monkeypatch.setattr(ai_suggest.shutil, "which", lambda name: None)
    assert suggest_with_ai("show my notes", COMMANDS.values(), runner=FakeRunner("notes")) == []


def test_prompt_lists_every_command_and_keeps_the_text_as_is():
    prompt = build_prompt("купи {commands} хліб", COMMANDS.values())
    assert all(command.usage in prompt for command in COMMANDS.values())
    assert prompt.rstrip().endswith("купи {commands} хліб")


def test_parse_keeps_known_commands_only_without_bullets_and_repeats():
    output = ("Sure! Here you go:\n1. add-note Buy bread\n- `notes`\nrm -rf /\n"
              "* notes\nsearch \"main st\"\nbirthdays 14\n")
    assert parse_suggestions(output, NAMES) == ["add-note Buy bread", "notes", 'search "main st"']


@pytest.mark.parametrize("error", [
    subprocess.TimeoutExpired("claude", 20),
    subprocess.CalledProcessError(1, "claude"),
    FileNotFoundError("claude"),
])
def test_failures_give_nothing(ai_on, error):
    assert suggest_with_ai("x", COMMANDS.values(), CLAUDE, FakeRunner(error=error)) == []


def test_unknown_command_shows_the_ai_options(ai_on, monkeypatch):
    monkeypatch.setattr(ai_suggest, "find_agent", lambda: CLAUDE)
    monkeypatch.setattr(ai_suggest, "run_agent", FakeRunner("add-note купити хліб\nnotes"))
    message = str(app.unknown_command("додай", "додай нотатку купити хліб"))
    assert message == ("Unknown command 'додай'. Maybe you meant:\n"
                       "  add-note купити хліб\n  notes")


def test_mistyped_name_is_answered_by_difflib_without_ai(ai_on, monkeypatch):
    monkeypatch.setattr(ai_suggest, "find_agent", lambda: pytest.fail("AI must not be asked"))
    assert "Did you mean 'add-note'?" in str(app.unknown_command("ad-note", "ad-note x"))
