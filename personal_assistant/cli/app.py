"""The command loop: read a line, run the command, save the data, until exit.

With -c, run the given command lines once instead (for scripts and AI agents).
"""

import argparse
import sys
from collections.abc import Callable

from prompt_toolkit import PromptSession
from prompt_toolkit.completion import WordCompleter
from rich.console import Console, RenderableType
from rich.text import Text

from personal_assistant.cli import ai_suggest
from personal_assistant.cli.base import AppState, Problem
from personal_assistant.cli.output import commands_table
from personal_assistant.cli.registry import COMMANDS, EXIT_COMMANDS, command_names, parse_input
from personal_assistant.cli.suggest import suggest_command
from personal_assistant.storage import StorageError, load_all, save_all

PROMPT = "> "

console = Console()


def make_reader() -> Callable[[str], str]:
    """Return a line reader: prompt_toolkit with completion in a terminal, input() otherwise."""
    if not sys.stdin.isatty():
        return input
    completer = WordCompleter(command_names(), ignore_case=True, sentence=True)
    session = PromptSession(completer=completer, complete_while_typing=True)
    return session.prompt


def unknown_command(name: str, line: str = "", use_ai: bool = True) -> Problem:
    """Explain that ``name`` is not a command and suggest what the user may have meant.

    A mistyped command name is guessed with difflib. Otherwise, when the AI
    suggestions are on and ``use_ai`` allows, an installed agent is asked about
    the whole ``line``.
    """
    unknown = f"Unknown command '{name}'."
    guess = suggest_command(name, command_names())
    if guess:
        return Problem(f"{unknown} Did you mean '{guess}'?", style="yellow")
    options = ask_ai(line or name) if use_ai else []
    if options:
        listed = "\n".join(f"  {option}" for option in options)
        return Problem(f"{unknown} Maybe you meant:\n{listed}", style="yellow")
    return Problem(f"{unknown} Type 'help' to see the commands.", style="yellow")


def ask_ai(text: str) -> list[str]:
    """Return the AI agent's suggestions for ``text``; [] when they are off or unavailable."""
    if not ai_suggest.enabled():
        return []
    agent = ai_suggest.find_agent()
    if agent is None:
        return []
    with console.status(f"Asking {agent.name} what you meant..."):
        return ai_suggest.suggest_with_ai(text, COMMANDS.values(), agent=agent)


def show(result: RenderableType) -> None:
    # Plain strings carry user data, so square brackets in them are not markup.
    console.print(result, markup=not isinstance(result, str))


def save(state: AppState) -> bool:
    """Save the data; on a failure print why and return False."""
    try:
        save_all(state.book, state.notes)
    except StorageError as error:
        console.print(Text(str(error), style="red"))
        return False
    return True


def handle(line: str, state: AppState) -> bool:
    """Run one line; return False when the user wants to leave."""
    name, args = parse_input(line)
    if not name:
        return True
    if name in EXIT_COMMANDS:
        return False
    command = COMMANDS.get(name)
    if command is None:
        show(unknown_command(name, line))
        return True
    show(command.run(args, state))
    if command.changes_data:
        save(state)
    return True


def run(state: AppState) -> None:
    read = make_reader()
    while True:
        try:
            line = read(PROMPT)
        except (KeyboardInterrupt, EOFError):  # Ctrl+C and Ctrl+D leave like 'exit'
            break
        if not handle(line, state):
            break
    console.print("Good bye!")


def parse_arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="assistant", description="Personal assistant: contacts and notes.")
    parser.add_argument(
        "-c", "--command", action="append", metavar="LINE",
        help="run one command line and exit, without the menu and the prompt; "
             "repeat for several lines")
    return parser.parse_args(argv)


def run_lines(lines: list[str], state: AppState) -> int:
    """Run command lines one after another without the prompt (the -c mode).

    Only the results are printed; a change is saved at once. The AI agent is
    not asked here, since the caller may itself be an agent. Return 1 when a
    line failed, was not a command or its change could not be saved, otherwise 0.
    """
    status = 0
    for line in lines:
        name, args = parse_input(line)
        if not name or name in EXIT_COMMANDS:
            continue
        command = COMMANDS.get(name)
        result = command.run(args, state) if command else unknown_command(name, line, False)
        show(result)
        if isinstance(result, Problem):
            status = 1
        elif command.changes_data and not save(state):
            status = 1  # the change is not on the disk
    return status


def main(argv: list[str] | None = None) -> int:
    """Start the assistant; return the exit code."""
    arguments = parse_arguments(argv)
    try:
        book, notes = load_all()
    except StorageError as error:
        console.print(Text(str(error), style="red"))
        console.print("The assistant was not started, so the saved data is not overwritten.")
        return 1
    state = AppState(book, notes)
    if arguments.command:
        return run_lines(arguments.command, state)
    console.print("[bold]Personal assistant[/bold]: contacts and notes.")
    console.print(commands_table(COMMANDS.values()))
    console.print("Type 'exit' or 'close' to leave.")
    try:
        run(state)
    finally:
        save(state)
    return 0
