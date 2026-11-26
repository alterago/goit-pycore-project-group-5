"""The -c mode: run command lines once, for scripts and AI agents."""

import subprocess
import sys

import pytest

from personal_assistant.cli import ai_suggest, app
from personal_assistant.cli.ai_suggest import AI_VARIABLE
from personal_assistant.storage import StorageError, load_all


def test_lines_run_in_order_and_the_data_is_saved(capsys):
    assert app.main(["-c", "add Bob 0501112233", "-c", "add-note Call Bob"]) == 0
    output = capsys.readouterr().out
    assert output.splitlines() == ["Contact added.", "Note 1 added."]
    book, notes = load_all()
    assert [p.value for p in book["Bob"].phones] == ["0501112233"]
    assert notes.get_note(1).text == "Call Bob"


def test_no_menu_and_no_prompt(capsys):
    app.main(["-c", "add Bob 0501112233", "-c", "show Bob"])
    output = capsys.readouterr().out
    assert "Commands" not in output and "> " not in output and "Good bye" not in output
    assert "0501112233" in output


@pytest.mark.parametrize("line", ["add Bob 123", "zzzz", "delete Nobody"])
def test_a_failed_line_gives_exit_code_1(capsys, line):
    assert app.main(["-c", "add Ann 0501112233", "-c", line]) == 1


def test_a_failed_line_does_not_stop_the_next_ones(capsys):
    assert app.main(["-c", "zzzz", "-c", "add Bob 0501112233"]) == 1
    book, _ = load_all()
    assert book.find("Bob") is not None


def test_ai_is_not_asked_in_this_mode(monkeypatch, capsys):
    monkeypatch.setenv(AI_VARIABLE, "1")
    monkeypatch.setattr(ai_suggest, "find_agent", lambda: pytest.fail("AI must not be asked"))
    assert app.main(["-c", "please list everything"]) == 1
    assert "Type 'help'" in capsys.readouterr().out


def test_runs_as_a_program():
    run = subprocess.run([sys.executable, "-m", "personal_assistant", "-c", "add Bob 0501112233",
                          "-c", "search bob"], capture_output=True, text=True, timeout=30)
    assert run.returncode == 0, run.stderr
    assert run.stdout.startswith("Contact added.") and "Bob" in run.stdout
    unknown = subprocess.run([sys.executable, "-m", "personal_assistant", "-c", "zzzz"],
                             capture_output=True, text=True, timeout=30)
    assert unknown.returncode == 1
    assert "Unknown command 'zzzz'" in unknown.stdout


def test_a_change_that_was_not_saved_gives_exit_code_1(monkeypatch, capsys):
    def cannot_save(book, notes):
        raise StorageError("Cannot save contacts.pkl: Permission denied.")

    monkeypatch.setattr(app, "save_all", cannot_save)
    assert app.main(["-c", "add Bob 0501112233"]) == 1
    assert "Cannot save" in capsys.readouterr().out
