"""Guessing the command the user meant when the command name is mistyped."""

import difflib
from collections.abc import Iterable

# How similar a typed word must be to a command to be taken for its typo.
# Real typos ('serch', 'ad-note', 'birthday') score 0.86-0.94; an ordinary word
# such as 'whose' scores 0.6 against 'close' — difflib's default cutoff.
SIMILARITY_CUTOFF = 0.75


def suggest_command(text: str, commands: Iterable[str]) -> str | None:
    """Return the command closest to ``text`` ('ad-note' -> 'add-note'), or None.

    The letter case of ``text`` does not matter.
    """
    matches = difflib.get_close_matches(text.lower(), list(commands), n=1,
                                        cutoff=SIMILARITY_CUTOFF)
    return matches[0] if matches else None
