# Personal Assistant

A console assistant that keeps an address book and notes. Team project of
group 5, Python Programming (GoIT Neoversity).

## Team

| Who | Role and work |
|---|---|
| Pavlo Galushko ([@alterago](https://github.com/alterago)) | TeamLead: the skeleton, tasks T1–T9, reviews |
| Ganna Chudutova ([@Dnipropress](https://github.com/Dnipropress)) | T1–T3: e-mail and address, contact search, deleting a contact — her versions are in a pull request; her own repository: [Dnipropress/GoIT-Py_fin_project](https://github.com/Dnipropress/GoIT-Py_fin_project) |
| Юлія Бондаренко, alexusswork | team members |
| Alexander Abramovich | mentor |

The tasks and their status: [TASKS.md](TASKS.md) and the
[issues](https://github.com/alterago/goit-pycore-project-group-5/issues).

## What it does

- Contacts: name, phones, birthday, e-mail, address; add, change, search, delete.
- Birthdays coming in the next N days.
- Validation of phones, e-mails and birthdays when a contact is added or changed.
- Notes: add, show, edit, delete, search; tags, search and sorting by tags.
- Command completion (Tab) and a guess of the command when its name is mistyped.
- Optional: work with an AI agent (Claude Code / Codex) both ways — see below.
- Optional: suggestions for free text from an AI agent installed on the computer (see below).
- The data is kept in `~/.personal_assistant/` and survives a restart.
- Before each save the previous files are copied to `~/.personal_assistant/backups/`;
  the last 5 copies of each file are kept.

## Install

Python 3.10 or newer.

**As a package** — then the `assistant` command works from any folder:

```bash
pipx install git+https://github.com/alterago/goit-pycore-project-group-5.git
```

Without pipx, install it with pip into a virtual environment:

```bash
python3 -m venv ~/.venvs/assistant
~/.venvs/assistant/bin/pip install git+https://github.com/alterago/goit-pycore-project-group-5.git
~/.venvs/assistant/bin/assistant
```

The data is kept in `~/.personal_assistant/` whatever folder the assistant is
started from.

**For development** — from a clone:

```bash
git clone https://github.com/alterago/goit-pycore-project-group-5.git
cd goit-pycore-project-group-5
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e '.[dev]'
```

## Run

```bash
assistant
# or
python -m personal_assistant
# one command without the menu
python -m personal_assistant -c "search olena"
```

The list of commands is shown once at start; type `help` to see it again,
`exit` or `close` (or Ctrl+D) to leave. Words with spaces go in quotes:

```text
> add John 0501234567
Contact added.
> add-birthday John 15.03.1990
Birthday saved.
> add-address John "Kyiv, Khreshchatyk St 1"
Address saved.
> add-note Call the mentor about the review
Note 1 added.
> birthdays 14
15.03.2026 (Sunday): John
```

| Command | What it does |
|---|---|
| `add <name> <phone>` | add a contact, or one more phone to it |
| `change <name> <old> <new>` | change a phone |
| `remove-phone <name> <phone>` | remove a phone |
| `show <name>` / `all` | show one contact / all contacts |
| `add-birthday <name> <DD.MM.YYYY>` | set a birthday |
| `add-email <name> <email>` | set an e-mail |
| `add-address <name> <address>` | set an address |
| `search <text>` | find contacts by any field |
| `delete <name>` | delete a contact |
| `birthdays [days]` | birthdays in the next 1–14 days (7 by default) |
| `add-note <text>` / `notes` | add a note / show all notes |
| `edit-note <id> <text>` / `delete-note <id>` | change / delete a note |
| `search-notes <text>` | find notes by text |
| `tag <id> <tag> [tag...]` | add tags to a note |
| `find-tag <tag>` / `notes-by-tags` | notes with a tag / notes sorted by tags |

## Working with AI agents (optional)

A mistyped command name is guessed without any AI: `ad-note` → "Did you mean
'add-note'?". On top of that, the assistant works with an AI agent installed on
this computer — the Claude Code CLI or the Codex CLI — both ways.

### The agent works with the assistant

Run single commands without the menu — for scripts and agents:

```bash
python -m personal_assistant -c "add Olena 0501112233" -c "birthdays 14"
```

Only the results are printed; a change is saved at once; the exit code is 1
when a line failed or its change could not be saved. In this repository Claude Code finds the skill
`.claude/skills/personal-assistant/SKILL.md` (Codex — the same skill in
`.agents/skills/`) and can do what you ask in your own words:

```bash
claude -p "Add Taras with phone 0631234567 to my assistant, then find him" \
  --allowedTools "Bash(python -m personal_assistant:*)"
```

In an interactive Claude Code session there are also the commands
`/contacts [text]`, `/notes [text | #tag]` and `/birthdays [days]`. The skill
tells the agent to ask you before it deletes anything.

### The assistant asks the agent

For a line that is not like any command, the assistant can ask the agent
(`claude -p` with no tools or, without it, `codex exec` in a read-only sandbox)
and show up to 3 command lines:

```text
> додай нотатку купити хліб
Unknown command 'додай'. Maybe you meant:
  add-note "купити хліб"
```

It is off by default, because the typed line is sent to the agent's service.
Turn it on for a session:

```bash
PERSONAL_ASSISTANT_AI=1 python -m personal_assistant
```

The assistant only shows the suggestions and never runs them. Without an agent,
or when it fails or takes longer than 20 seconds, it shows "Type 'help'". It is
not used in the `-c` mode. The instructions for the agent are in
`personal_assistant/cli/prompts/suggest_command.md`.

## Development

```bash
pip install -e '.[dev]'
pre-commit install        # flake8 and whitespace checks before each commit
pytest                    # tests
flake8                    # PEP 8
```

Set `PERSONAL_ASSISTANT_HOME` to keep the data in another folder (the tests
do this, so they never touch your real data).

### Layout

```text
personal_assistant/
  fields.py          Field and its subclasses: Name, Phone, Birthday, Email, Address
  contacts.py        Record (one contact) and AddressBook
  birthdays.py       date helpers for birthdays
  notes.py           Note and NoteBook
  storage.py         saving and loading in the user's folder
  cli/
    app.py           the command loop (prompt_toolkit), start and exit
    registry.py      all commands by name, parsing of the input line
    base.py          AppState, Command, the error-handling decorator
    contact_commands.py, note_commands.py   command handlers
    output.py        rich tables
    suggest.py       guessing a mistyped command (difflib)
    ai_suggest.py    optional suggestions for free text from claude / codex
    prompts/         the instructions the AI agent gets
.claude/             Claude Code: skills/personal-assistant, commands/
.agents/skills/      the same skill for Codex
tests/               tests of the core
tests/tasks/         tests of the team tasks (see TASKS.md)
```

### How we work

- The tasks are in [TASKS.md](TASKS.md). Take one, make a branch
  `t<number>-<short-name>`, open a pull request to `main`.
- An unfinished part raises `NotImplementedError("T<n>: ...")`; the
  assistant answers "Not implemented yet (T<n>...)" instead of crashing.
- Each task has its tests in `tests/tasks/`. They are marked as expected to
  fail; when your code is ready, delete the `pytestmark = ...` line in your
  task's test file and make all of them pass.
- Before a pull request: `pytest` and `flake8` are clean.
