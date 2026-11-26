---
description: Show the personal assistant's notes, or find them by text or by a tag
argument-hint: "[text | #tag]"
allowed-tools: Bash(python -m personal_assistant:*), Bash(.venv/bin/python -m personal_assistant:*)
---

Use the personal-assistant skill. If "$ARGUMENTS" is empty, run
`python -m personal_assistant -c notes`. If it starts with `#`, run
`python -m personal_assistant -c "find-tag $ARGUMENTS"`; otherwise run
`python -m personal_assistant -c 'search-notes "$ARGUMENTS"'`. Show the result to the user as it is.
