"""Input validation helpers used by CLI commands before touching the model layer."""

import re
from datetime import datetime

from models.task import VALID_STATUSES

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def validate_email(email: str) -> str:
    """Return normalised email or raise ValueError."""
    email = email.strip().lower()
    if not _EMAIL_RE.match(email):
        raise ValueError(f"Invalid email address: {email!r}")
    return email


def validate_date(date_str: str) -> str:
    """Accept YYYY-MM-DD; raise ValueError with a hint on bad input."""
    date_str = date_str.strip()
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return date_str
    except ValueError:
        raise ValueError(f"Date must be YYYY-MM-DD format. Got: {date_str!r}")


def validate_status(status: str) -> str:
    """Return lowered status or raise ValueError listing valid choices."""
    s = status.lower().strip()
    if s not in VALID_STATUSES:
        raise ValueError(
            f"Status must be one of {list(VALID_STATUSES)}. Got: {status!r}"
        )
    return s
