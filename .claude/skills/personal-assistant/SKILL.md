---
name: personal-assistant
description: Work with the user's personal assistant — their contacts (phones, birthdays, e-mails, addresses) and notes with tags — by running its commands. Use when the user asks to add, change, find or delete a contact, see whose birthday is coming, or add, find, edit, tag or delete a note.
---

# Personal assistant

The personal assistant in this repository keeps the user's contacts and notes.
You work with it only through its commands; never open or change its data
files yourself.

## How to run a command

From the repository folder, with the project's environment active (or
`.venv/bin/python` instead of `python`):

```bash
python -m personal_assistant -c "<command line>"
```

- Several lines in one run: repeat `-c` — `-c "add Ann 0501234567" -c "show Ann"`.
- A value with spaces goes in double quotes inside the line:
  `-c 'add-address Ann "Kyiv, Main St 1"'`.
- Only the results are printed, no menu. A change is saved at once.
- Exit code 0 — every line worked; 1 — a line failed (bad value, not found,
  unknown command, the change could not be saved); its message is printed.
  Read it and tell the user.
- The data lives in `~/.personal_assistant/`, or in the folder named by
  `PERSONAL_ASSISTANT_HOME` when it is set. Do not change that variable unless
  the user asks.

## Commands

| Command | What it does |
|---|---|
| `add <name> <phone>` | add a contact or a phone to it |
| `change <name> <old> <new>` | change a phone |
| `remove-phone <name> <phone>` | remove a phone |
| `show <name>` | show one contact |
| `all` | show all contacts |
| `add-birthday <name> <DD.MM.YYYY>` | set a birthday |
| `add-email <name> <email>` | set an e-mail |
| `add-address <name> <address>` | set an address |
| `search <text>` | find contacts by any field |
| `delete <name>` | delete a contact |
| `birthdays [days]` | birthdays in the next 1-14 days (default 7) |
| `add-note <text>` | add a note |
| `notes` | show all notes |
| `edit-note <id> <text>` | change a note's text |
| `delete-note <id>` | delete a note |
| `search-notes <text>` | find notes by text |
| `tag <id> <tag> [tag...]` | add tags to a note |
| `find-tag <tag>` | notes with a tag |
| `notes-by-tags` | notes sorted by tags |

Values the assistant checks: a phone is exactly 10 digits (`0501234567`); a
birthday is `DD.MM.YYYY`; an e-mail is like `name@example.com`; a tag is one
word. Bring the user's value to this form before the call when the meaning is
clear (for example `+38 050 123 45 67` → `0501234567`); otherwise ask.

## Rules

1. Before `delete` or `delete-note`, show the user what will be deleted
   (`show <name>` / `notes`) and ask for a yes. Run it only after the yes.
2. To find a note's id, run `notes` or `search-notes` first; never guess an id.
3. Show the user the assistant's answer as it is; when a line failed, say which
   one and why.
4. Do not run anything else on the user's data: no editing of `*.pkl` files, no
   scripts that load them.

## Examples

```bash
python -m personal_assistant -c "add Olena 0501112233" -c "add-birthday Olena 01.12.1991"
python -m personal_assistant -c "birthdays 14"
python -m personal_assistant -c 'add-note "Prepare the demo"' -c "tag 1 project"
python -m personal_assistant -c "search olena"
```
