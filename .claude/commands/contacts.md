---
description: Show the personal assistant's contacts, or find them by any field
argument-hint: "[text to find]"
allowed-tools: Bash(python -m personal_assistant:*), Bash(.venv/bin/python -m personal_assistant:*)
---

Use the personal-assistant skill. If "$ARGUMENTS" is empty, run
`python -m personal_assistant -c all`; otherwise run
`python -m personal_assistant -c 'search "$ARGUMENTS"'`. Show the result to the user as it is.
