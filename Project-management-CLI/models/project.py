"""Project model — a collection of tasks owned by a user."""

import uuid
from datetime import datetime

from .task import Task


class Project:
    """A named initiative assigned to a user, composed of tasks."""

    _registry: dict[str, "Project"] = {}

    def __init__(
        self,
        title: str,
        user_id: str,
        description: str = "",
        due_date: str = "",
        project_id: str = None,
    ):
        self._id = project_id or str(uuid.uuid4())
        self._title = self._validate_title(title)
        self._user_id = user_id
        self._description = description.strip()
        self._due_date = due_date
        self._created_at = datetime.now().isoformat()
        Project._registry[self._id] = self

    # --- properties ---
    @property
    def id(self) -> str:
        return self._id

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        self._title = self._validate_title(value)

    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        self._description = value.strip()

    @property
    def due_date(self) -> str:
        return self._due_date

    @due_date.setter
    def due_date(self, value: str):
        self._due_date = value

    @property
    def created_at(self) -> str:
        return self._created_at

    @property
    def tasks(self) -> list[Task]:
        return Task.for_project(self._id)

    # --- task helpers ---
    def add_task(self, title: str, assigned_to: str = "", status: str = "todo") -> Task:
        return Task(title=title, project_id=self._id, assigned_to=assigned_to, status=status)

    def get_task_by_title(self, title: str) -> "Task | None":
        for t in self.tasks:
            if t.title.lower() == title.lower():
                return t
        return None

    def completion_rate(self) -> float:
        """Return fraction (0.0–1.0) of tasks marked done."""
        all_tasks = self.tasks
        if not all_tasks:
            return 0.0
        done = sum(1 for t in all_tasks if t.status == "done")
        return done / len(all_tasks)

    # --- static validators ---
    @staticmethod
    def _validate_title(title: str) -> str:
        title = title.strip()
        if not title:
            raise ValueError("Project title cannot be empty.")
        return title

    # --- class-level helpers ---
    @classmethod
    def get_by_id(cls, project_id: str) -> "Project | None":
        return cls._registry.get(project_id)

    @classmethod
    def get_by_title(cls, title: str) -> "Project | None":
        for p in cls._registry.values():
            if p.title.lower() == title.lower():
                return p
        return None

    @classmethod
    def for_user(cls, user_id: str) -> list["Project"]:
        return [p for p in cls._registry.values() if p.user_id == user_id]

    @classmethod
    def all(cls) -> list["Project"]:
        return list(cls._registry.values())

    @classmethod
    def clear_registry(cls):
        cls._registry.clear()

    # --- serialisation ---
    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "title": self._title,
            "user_id": self._user_id,
            "description": self._description,
            "due_date": self._due_date,
            "created_at": self._created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        proj = cls(
            title=data["title"],
            user_id=data["user_id"],
            description=data.get("description", ""),
            due_date=data.get("due_date", ""),
            project_id=data["id"],
        )
        proj._created_at = data.get("created_at", proj._created_at)
        return proj

    def __repr__(self) -> str:
        return f"Project(id={self._id!r}, title={self._title!r})"

    def __str__(self) -> str:
        due = f" (due {self._due_date})" if self._due_date else ""
        tasks = self.tasks
        return f"[Project] {self._title}{due} — {len(tasks)} task(s)"
