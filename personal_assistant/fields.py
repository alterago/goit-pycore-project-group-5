"""Contact fields. Each field checks its value when it is created."""

import re
from datetime import date, datetime

PHONE_LENGTH = 10
DATE_FORMAT = "%d.%m.%Y"

# A valid e-mail address by the HTML standard (WHATWG, input type=email):
# https://html.spec.whatwg.org/multipage/input.html#valid-e-mail-address
# The one change: the domain must have a dot (name@domain.tld), so "john@example" is refused.
_EMAIL_LOCAL = r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+"
_EMAIL_LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
EMAIL_PATTERN = re.compile(rf"{_EMAIL_LOCAL}@{_EMAIL_LABEL}(?:\.{_EMAIL_LABEL})+")
# On top of WHATWG, what mail servers refuse: the name is an RFC 5322 dot-atom (no dot
# at its start or end, no two dots in a row), the top-level domain is 2+ letters.
_EMAIL_SERVER_RULES = re.compile(r"[^.@]+(?:\.[^.@]+)*@.+\.[a-zA-Z]{2,}")


class Field:
    """Base class: a value with equality and a text form."""

    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)

    def __eq__(self, other):
        return type(self) is type(other) and self.value == other.value

    def __hash__(self):
        return hash((type(self), self.value))


class Name(Field):
    """Contact name, a required field."""

    def __init__(self, value: str):
        value = (value or "").strip()
        if not value:
            raise ValueError("Name is required.")
        super().__init__(value)


class Phone(Field):
    """Phone number of exactly 10 digits."""

    def __init__(self, value: str):
        if not (len(value) == PHONE_LENGTH and value.isdigit()):
            raise ValueError(f"Phone must contain exactly {PHONE_LENGTH} digits.")
        super().__init__(value)


class Birthday(Field):
    """Birthday given as DD.MM.YYYY and stored as a date."""

    def __init__(self, value: str):
        try:
            birthday = datetime.strptime(value, DATE_FORMAT).date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY") from None
        if birthday > date.today():
            raise ValueError("Birthday cannot be in the future.")
        super().__init__(birthday)

    def __str__(self):
        return self.value.strftime(DATE_FORMAT)


class Email(Field):
    """Електронна адреса, наприклад ganna@example.com."""

    def __init__(self, value: str):
        """Прибрати пробіли по краях і перевірити електронну адресу."""
        value = value.strip()
        if not (EMAIL_PATTERN.fullmatch(value) and _EMAIL_SERVER_RULES.fullmatch(value)):
            raise ValueError(f"Invalid e-mail: '{value}'. Use the form name@domain.tld.")
        super().__init__(value)


class Address(Field):
    """Поштова адреса як непорожній текст."""

    def __init__(self, value: str):
        """Прибрати пробіли по краях і відхилити порожню адресу."""
        value = value.strip()
        if not value:
            raise ValueError("Address is required.")
        super().__init__(value)
