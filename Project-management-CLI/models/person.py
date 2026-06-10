"""Base Person class — shared identity fields for any human actor in the system."""

import uuid
from datetime import datetime


class Person:
    """Abstract base representing a human with a name, email, and system ID."""

    def __init__(self, name: str, email: str, person_id: str = None):
        self._id = person_id or str(uuid.uuid4())
        self._name = self._validate_name(name)
        self._email = email
        self._created_at = datetime.now().isoformat()

    # --- name property ---
    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str):
        self._name = self._validate_name(value)

    # --- email property ---
    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str):
        self._email = value

    @property
    def id(self) -> str:
        return self._id

    @property
    def created_at(self) -> str:
        return self._created_at

    @staticmethod
    def _validate_name(name: str) -> str:
        name = name.strip()
        if not name:
            raise ValueError("Name cannot be empty.")
        return name

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "name": self._name,
            "email": self._email,
            "created_at": self._created_at,
        }

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self._id!r}, name={self._name!r})"

    def __str__(self) -> str:
        return f"{self._name} <{self._email}>"
