"""Notes: a text note with tags and the notebook that keeps notes by id."""

from collections import UserDict
from datetime import datetime


def check_text(text: str) -> str:
    """Return the stripped text or raise ValueError when it is empty."""
    text = (text or "").strip()
    if not text:
        raise ValueError("Note text cannot be empty.")
    return text


def normalize_tag(tag: str) -> str:
    """Return the tag in its stored form: lowercase, without a leading '#'.

    Raise ValueError when the tag is empty or has more than one word.
    """
    tag = (tag or "").strip()
    tag = tag.lstrip("#")
    tag = tag.lower()
    if not tag or len(tag.split()) > 1:
        raise ValueError("A tag is one word, for example: python")
    return tag


class Note:
    """A text note. Tags are lowercase words without spaces."""

    def __init__(self, text: str):
        self.text = check_text(text)
        self.tags: list[str] = []
        self.created = datetime.now()

    def add_tag(self, tag: str) -> None:
        """Add a tag once: '#Python' and 'python' are the same tag."""
        clean = normalize_tag(tag)
        if clean in self.tags:
            return
        self.tags.append(clean)

    def __str__(self):
        tags = f" [{', '.join('#' + t for t in self.tags)}]" if self.tags else ""
        return f"{self.text}{tags}"


class NoteBook(UserDict):
    """Notes by their id: 1, 2, 3... An id is never reused."""

    last_id = 0

    def add(self, note: Note) -> int:
        self.last_id += 1
        self.data[self.last_id] = note
        return self.last_id

    def get_note(self, note_id: int) -> Note:
        """Return the note or raise KeyError when there is no such id."""
        if note_id not in self.data:
            raise KeyError(f"note {note_id}")
        return self.data[note_id]

    def edit(self, note_id: int, text: str) -> Note:
        """Check the new text first, then put it into the note and return the note."""
        new_text = check_text(text)
        note = self.get_note(note_id)
        note.text = new_text
        return note

    def delete(self, note_id: int) -> None:
        """Delete the note; raise KeyError when there is no such id."""
        if note_id not in self.data:
            raise KeyError(f"note {note_id}")
        del self.data[note_id]

    def search(self, query: str) -> list[tuple[int, Note]]:
        """Return (id, note) for notes whose text contains ``query``, ignoring case."""
        query = query.lower()
        found = []
        for note_id in sorted(self.data):
            note = self.data[note_id]
            if query in note.text.lower():
                found.append((note_id, note))
        return found

    def find_by_tag(self, tag: str) -> list[tuple[int, Note]]:
        """Return (id, note) for notes with the tag, in id order.

        The tag is compared in its stored form: '#Python' finds 'python'.
        """
        tag = normalize_tag(tag)
        return [(note_id, note) for note_id, note in sorted(self.data.items())
                if tag in note.tags]

    def sorted_by_tags(self) -> list[tuple[int, Note]]:
        """Return all (id, note) sorted by their tags in alphabetical order.

        Notes are compared by their sorted tag lists; notes without tags go
        last; notes with the same tags keep the id order.
        """
        def key(item: tuple[int, Note]):
            note_id, note = item
            return (not note.tags, sorted(note.tags), note_id)

        return sorted(self.data.items(), key=key)
