"""T1 — e-mail and address in a contact. Delete the `pytestmark` line when the task is done.

ТЗ: «Зберігати контакти з іменами, адресами, номерами телефонів, email та днями народження»;
«Валідація номера телефону та електронної пошти під час додавання або редагування контакту».
"""

import pytest

from personal_assistant.contacts import Record
from personal_assistant.fields import Address, Email


def test_email_is_stored_stripped():
    assert Email(" john.doe+work@mail.example.com ").value == "john.doe+work@mail.example.com"


@pytest.mark.parametrize("bad", ["", "john", "john@", "@example.com", "john@example",
                                 "jo hn@example.com", "john@@example.com"])
def test_bad_email_is_rejected(bad):
    with pytest.raises(ValueError, match="^Invalid e-mail"):
        Email(bad)


def test_address_is_stored_stripped():
    assert Address("  Kyiv, Khreshchatyk St 1 ").value == "Kyiv, Khreshchatyk St 1"


@pytest.mark.parametrize("bad", ["", "   "])
def test_empty_address_is_rejected(bad):
    with pytest.raises(ValueError):
        Address(bad)


def test_record_shows_email_and_address():
    record = Record("John")
    record.set_email("john@example.com")
    record.set_address("Kyiv")
    assert str(record) == "John: no phones, email: john@example.com, address: Kyiv"


# Command level: what the user sees.

def test_cmd_add_email_shows_in_contact(cli):
    assert cli("add-email John john@example.com") == "E-mail saved."
    assert "john@example.com" in cli("show John")


def test_cmd_bad_email_is_reported_and_not_saved(cli, state):
    assert cli("add-email John john@").startswith("Invalid e-mail")
    assert state.book["John"].email is None


def test_cmd_add_address_with_and_without_quotes(cli, state):
    assert cli('add-address John "Kyiv, Main St 1"') == "Address saved."
    assert state.book["John"].address.value == "Kyiv, Main St 1"
    cli("add-address Jane Lviv Market Sq 5")
    assert state.book["Jane"].address.value == "Lviv Market Sq 5"


def test_email_and_address_survive_restart(cli, reload):
    cli("add-email John john@example.com")
    cli("add-address John Kyiv")
    john = reload().book["John"]
    assert (john.email.value, john.address.value) == ("john@example.com", "Kyiv")


def test_cmd_bad_email_message_shows_what_was_typed(cli):
    assert cli("add-email John john@") == "Invalid e-mail: 'john@'. Use the form name@domain.tld."


# The check follows the HTML standard (WHATWG, input type=email) and also needs a dot
# in the domain: https://html.spec.whatwg.org/multipage/input.html#valid-e-mail-address

@pytest.mark.parametrize("good", ["o.k+tag@sub.example.com.ua", "a!#$%&'*+/=?^_`{|}~-@example.com",
                                  "x@a-b.co", f"x@{'a' * 63}.com"])
def test_email_allowed_by_whatwg_is_accepted(good):
    assert Email(good).value == good


@pytest.mark.parametrize("bad", ["a@-mail.com", "a@mail-.com", "a@mail..com", "a@.mail.com",
                                 "іван@mail.com", "a@пошта.укр", "a(b)@mail.com",
                                 f"x@{'a' * 64}.com", "a@localhost"])
def test_email_refused_by_whatwg_or_without_a_dot_is_rejected(bad):
    with pytest.raises(ValueError, match="^Invalid e-mail"):
        Email(bad)


# On top of WHATWG: what mail servers refuse. The name is an RFC 5322 dot-atom (no dot at
# its start or end, no two dots in a row); the top-level domain is 2+ letters.

@pytest.mark.parametrize("bad", [".a@mail.com", "a.@mail.com", "a..b@mail.com",
                                 "a@mail.c", "a@mail.123", "a@mail.c0m"])
def test_email_a_mail_server_would_refuse_is_rejected(bad):
    with pytest.raises(ValueError, match="^Invalid e-mail"):
        Email(bad)


def test_email_with_dots_inside_the_name_and_a_long_zone_is_accepted():
    assert Email("o.k.x@mail.example.museum").value == "o.k.x@mail.example.museum"
