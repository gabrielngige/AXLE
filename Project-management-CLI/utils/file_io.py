"""Handles all JSON persistence — load and save for users, projects, and tasks."""

import json
import os
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"

_FILES = {
    "users": DATA_DIR / "users.json",
    "projects": DATA_DIR / "projects.json",
    "tasks": DATA_DIR / "tasks.json",
}


class FileIO:
    """Thin wrapper around JSON read/write with graceful error handling."""

    @staticmethod
    def _ensure_data_dir():
        DATA_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def load(entity: str) -> list[dict]:
        """Return a list of dicts from the entity's JSON file, or [] on any error."""
        path = _FILES.get(entity)
        if path is None:
            raise ValueError(f"Unknown entity type: {entity!r}")
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data if isinstance(data, list) else []
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as exc:
            print(f"[warn] {path.name} is malformed ({exc}). Starting with empty list.")
            return []

    @staticmethod
    def save(entity: str, records: list[dict]):
        """Persist a list of dicts to the entity's JSON file."""
        FileIO._ensure_data_dir()
        path = _FILES.get(entity)
        if path is None:
            raise ValueError(f"Unknown entity type: {entity!r}")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, ensure_ascii=False)
