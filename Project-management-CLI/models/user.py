"""User model — a Person that owns projects."""

from .person import Person


class User(Person):
    """A registered user who can own projects and be assigned tasks."""

    # Class-level registry for quick lookups without re-reading JSON.
    _registry: dict[str, "User"] = {}

    def __init__(self, name: str, email: str, user_id: str = None):
        super().__init__(name, email, person_id=user_id)
        User._registry[self._id] = self

    # --- class-level helpers ---
    @classmethod
    def get_by_id(cls, user_id: str) -> "User | None":
        return cls._registry.get(user_id)

    @classmethod
    def get_by_name(cls, name: str) -> "User | None":
        """Case-insensitive name lookup."""
        for user in cls._registry.values():
            if user.name.lower() == name.lower():
                return user
        return None

    @classmethod
    def all(cls) -> list["User"]:
        return list(cls._registry.values())

    @classmethod
    def clear_registry(cls):
        """Reset registry — used when reloading from disk."""
        cls._registry.clear()

    # --- serialisation ---
    def to_dict(self) -> dict:
        base = super().to_dict()
        return base

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        user = cls(
            name=data["name"],
            email=data.get("email", ""),
            user_id=data["id"],
        )
        user._created_at = data.get("created_at", user._created_at)
        return user

    def __str__(self) -> str:
        return f"[User] {self._name} ({self._email})"
