from personal_assistant.contacts import Record
from personal_assistant.notes import Note, NoteBook
from personal_assistant.storage import BACKUP_DIR, CONTACTS_FILE, KEEP_BACKUPS, load_all, save_all


def test_data_survives_a_restart(book):
    notes = NoteBook()
    notes.add(Note("call John"))
    save_all(book, notes)

    loaded_book, loaded_notes = load_all()
    assert str(loaded_book["John"]) == str(book["John"])
    assert loaded_notes.get_note(1).text == "call John"
    assert loaded_notes.add(Note("next")) == 2  # ids go on after a restart


def test_no_files_give_empty_books():
    book, notes = load_all()
    assert len(book) == 0 and len(notes) == 0


def test_damaged_file_is_set_aside(data_home):
    (data_home / CONTACTS_FILE).write_bytes(b"not a pickle")
    book, _ = load_all()
    assert len(book) == 0
    assert (data_home / f"{CONTACTS_FILE}.corrupted").exists()


def test_each_save_keeps_the_previous_file_as_a_backup(book, data_home):
    save_all(book, NoteBook())
    first = (data_home / CONTACTS_FILE).read_bytes()
    book.delete("Jane")
    save_all(book, NoteBook())
    backups = sorted((data_home / BACKUP_DIR).glob("contacts-*.pkl"))
    assert [b.read_bytes() for b in backups] == [first]


def test_only_the_last_backups_are_kept(book, data_home):
    saved = []
    for _ in range(KEEP_BACKUPS + 3):
        save_all(book, NoteBook())
        saved.append((data_home / CONTACTS_FILE).read_bytes())
        book.add_record(Record(f"N{len(saved)}"))
    backups = sorted((data_home / BACKUP_DIR).glob("contacts-*.pkl"))
    assert len(backups) == KEEP_BACKUPS
    assert [b.read_bytes() for b in backups] == saved[-KEEP_BACKUPS - 1:-1]


def test_the_first_save_makes_no_backup(book, data_home):
    save_all(book, NoteBook())
    assert not (data_home / BACKUP_DIR).exists()
