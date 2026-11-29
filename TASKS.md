# Tasks

Every task is a line of the project's ТЗ (the «Персональний помічник» sheet):
the ТЗ words are quoted in each task. Each task is also a GitHub issue with a
checklist (links in the table).

Already done in the core (not tasks): contacts with names, phones and
birthdays; phone and birthday validation; changing a phone; adding and showing
notes; saving to the user's folder and loading after a restart; the command
loop.

How to take a task:

1. Assign the issue to yourself and write in the team chat.
2. Branch `t<number>-<short-name>` from `main`.
3. Delete the `pytestmark = ...` line in the task's test file in `tests/tasks/`,
   write the code, make `pytest` and `flake8` clean. You may add tests; do not
   weaken the given ones.
4. Try the commands by hand in `python -m personal_assistant`.
5. Pull request to `main` with `Closes #<issue>`, one reviewer from the team.

| # | Task | Where | Issue | Status |
|---|------|-------|-------|--------|
| T1 | E-mail and address in a contact | `fields.py`: `Email`, `Address` | [#10](https://github.com/alterago/goit-pycore-project-group-5/issues/10) | done |
| T2 | Contact search | `contacts.py`: `AddressBook.search` | [#11](https://github.com/alterago/goit-pycore-project-group-5/issues/11) | done |
| T3 | Delete a contact | `contacts.py`: `AddressBook.delete` | [#12](https://github.com/alterago/goit-pycore-project-group-5/issues/12) | done |
| T4 | Birthdays in the next N days | `contacts.py`: `AddressBook.upcoming_birthdays` | [#13](https://github.com/alterago/goit-pycore-project-group-5/issues/13) | done |
| T5 | Search, edit and delete notes | `notes.py`: `NoteBook.search`, `edit`, `delete` | [#14](https://github.com/alterago/goit-pycore-project-group-5/issues/14) | done |
| T6 | Add tags to notes (extra) | `notes.py`: `Note.add_tag` | [#15](https://github.com/alterago/goit-pycore-project-group-5/issues/15) | done |
| T7 | Search and sort notes by tags (extra) | `notes.py`: `NoteBook.find_by_tag`, `sorted_by_tags` | [#16](https://github.com/alterago/goit-pycore-project-group-5/issues/16) | done |
| T8 | Guess a mistyped command (extra) | `cli/suggest.py`: `suggest_command` | [#17](https://github.com/alterago/goit-pycore-project-group-5/issues/17) | done |
| T9 | Work with AI agents both ways (team's addition) | `cli/app.py` (`-c`), `cli/ai_suggest.py`, `.claude/`, `.agents/` | [#18](https://github.com/alterago/goit-pycore-project-group-5/issues/18) | done |

Where the ТЗ says nothing about a detail, the rule below is the team's choice
and is marked so.

## T1 — E-mail and address in a contact

ТЗ: «Зберігати контакти з іменами, адресами, номерами телефонів, email та днями
народження»; «Валідація номера телефону та електронної пошти під час додавання
або редагування контакту».

- `Email(value)`: strip spaces; reject a value that is not a valid e-mail address by the HTML standard (WHATWG) with a dot in the domain, like `name@domain.tld`; also refuse what mail servers refuse: a dot at the start or end of the name, two dots in a row, a top-level domain that is not 2+ letters
  with `ValueError` whose message starts with `Invalid e-mail` (team's choice of
  the message and of the check: one `@`, a dot in the domain, no spaces).
- `Address(value)`: strip spaces; an empty address is `ValueError`. The ТЗ asks
  only to store it — no other checks.

Tests: `tests/tasks/test_t1_email_address.py`.

## T2 — Contact search

ТЗ: «Здійснювати пошук контактів серед контактів книги»; «Пошук контактів за
різними критеріями (наприклад, за іменем)».

- `AddressBook.search(query)`: records whose name, any phone, e-mail or address
  contains `query`, ignoring the case, in the order they were added; `[]` when
  none.

Tests: `tests/tasks/test_t2_contact_search.py`.

## T3 — Delete a contact

ТЗ: «Редагувати та видаляти записи з книги контактів»; «Редагування та видалення
контактів». Editing is already there (`change`, `add-birthday`, `add-email`,
`add-address`); deleting is the task.

- `AddressBook.delete(name)`: find the record ignoring the case and remove it;
  `KeyError(f"contact {name}")` when there is none.

Tests: `tests/tasks/test_t3_delete_contact.py`.

## T4 — Birthdays in the next N days

ТЗ: «Виводити список контактів, у яких день народження через задану кількість
днів від поточної дати».

- `AddressBook.upcoming_birthdays(days, today=None)`: `(birthday date, record)`
  for every contact whose next birthday is from `today` to `today + days`, both
  included, sorted by date; without a birthday — skipped. Use
  `birthdays.next_birthday()`.

Tests: `tests/tasks/test_t4_birthdays.py`.

## T5 — Search, edit and delete notes

ТЗ: «Проводити пошук за нотатками»; «Редагувати та видаляти нотатки»; «Пошук,
редагування та видалення нотаток».

- `NoteBook.search(query)`: `(id, note)` whose text contains `query`, ignoring
  the case, in id order.
- `NoteBook.edit(note_id, text)`: check the text with `check_text` (the old text
  stays on error), replace it, return the note.
- `NoteBook.delete(note_id)`. Edit and delete raise `KeyError` for an unknown id.

Tests: `tests/tasks/test_t5_notes_search_edit_delete.py`.

## T6 — Add tags to notes (extra part)

ТЗ, додаткові вимоги: «Додавати в нотатки "теги", ключові слова, що описують
тему та предмет запису»; «Додавання "тегів" до нотаток».

- `Note.add_tag(tag)`: team's choice of the tag form — lowercase, without a
  leading `#`, one word; empty or with a space is `ValueError`; the same tag
  twice is kept once.

Tests: `tests/tasks/test_t6_add_tags.py`.

## T7 — Search and sort notes by tags (extra part)

ТЗ, додаткові вимоги: «Здійснювати пошук та сортування нотаток за ключовими
словами (тегами)»; «Пошук та сортування нотаток за "тегами"».

- `NoteBook.find_by_tag(tag)`: `(id, note)` with that tag (compared like T6:
  without `#`, ignoring the case), in id order.
- `NoteBook.sorted_by_tags()`: all `(id, note)` sorted by the note's sorted tag
  list; notes without tags last (team's choice of the order).

Tests: `tests/tasks/test_t7_search_sort_by_tags.py` (they set tags directly, so
T7 does not wait for T6).

## T8 — Guess a mistyped command (extra part)

ТЗ, додаткові вимоги, «Інтелектуальний аналіз»: «Помічник повинен вгадувати, що
хоче від нього користувач, на основі введеного тексту та пропонувати найближчу
команду для виконання». Not in the TECH acceptance criteria. The mentor
(26.11.2026): no points above 100 for it, difflib is a fitting way.

- `suggest_command(text, commands)`: the command closest to `text`, ignoring
  the case, or `None` when nothing is close (difflib, cutoff 0.75 — team's
  choice, so an ordinary word is not taken for a typo). The loop prints
  "Did you mean '...'?".

Tests: `tests/tasks/test_t8_suggest_command.py`.

## T9 — Work with AI agents both ways (team's addition)

Not a line of the ТЗ: the team's extension of «Інтелектуальний аналіз». The
mentor (26.11.2026): «чудова можливість розширити функціональність», no points
above 100; extensions must complement the main functions.

- The agent works with the assistant: the `-c "<line>"` mode (several `-c`;
  results only; saved at once; exit code 1 on a failed line; no AI asked); the
  skill `.claude/skills/personal-assistant/SKILL.md` and the same for Codex in
  `.agents/skills/`; Claude Code commands `/contacts`, `/notes`, `/birthdays`.
- The assistant asks the agent: for a line unlike any command, with
  `PERSONAL_ASSISTANT_AI=1`, `claude --tools "" -p <prompt>` or
  `codex exec --sandbox read-only --ephemeral ...` with the prompt in
  `cli/prompts/suggest_command.md`; up to 3 suggestions, never run.

Tests: `tests/test_one_shot.py`, `tests/test_agent_skill.py`, `tests/test_ai_suggest.py`.
