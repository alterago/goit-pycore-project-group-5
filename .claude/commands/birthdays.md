---
description: Show whose birthday is coming in the next 1-14 days (7 by default)
argument-hint: "[days]"
allowed-tools: Bash(python -m personal_assistant:*), Bash(.venv/bin/python -m personal_assistant:*)
---

Use the personal-assistant skill. Run `python -m personal_assistant -c "birthdays $ARGUMENTS"`
(without a number it shows the next 7 days). Show the result to the user as it is.
