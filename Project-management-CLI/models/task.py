"""Task model — a unit of work belonging to a Project."""

import uuid
from datetime import datetime

VALID_STATUSES = ("todo", "in-progress", "done")


class Task:
    """A discrete work item scoped to a project."""

    _registry: dict[str, "Task"] = {}

    def __init__(
        self,
        title: str,
        project_id: str,
        assigned_to: str = "",
        status: str = "todo",
        task_id: str = None,
    ):
        self._id = task_id or str(uuid.uuid4())
        self._title = self._validate_title(title)
        self._project_id = project_id
        self._assigned_to = assigned_to
        self._status = self._validate_status(status)
        self._created_at = datetime.now().isoformat()
        Task._registry[self._id] = self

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
    def project_id(self) -> str:
        return self._project_id

    @property
    def assigned_to(self) -> str:
        return self._assigned_to

    @assigned_to.setter
    def assigned_to(self, value: str):
        self._assigned_to = value

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        self._status = self._validate_status(value)

    @property
    def created_at(self) -> str:
        return self._created_at

    def mark_complete(self):
        self._status = "done"

    def mark_in_progress(self):
        self._status = "in-progress"

    # --- static validators ---
    @staticmethod
    def _validate_title(title: str) -> str:
        title = title.strip()
        if not title:
            raise ValueError("Task title cannot be empty.")
        return title

    @staticmethod
    def _validate_status(status: str) -> str:
        s = status.lower().strip()
        if s not in VALID_STATUSES:
            raise ValueError(f"Status must be one of {VALID_STATUSES}. Got: {status!r}")
        return s

    # --- class-level helpers ---
    @classmethod
    def get_by_id(cls, task_id: str) -> "Task | None":
        return cls._registry.get(task_id)

    @classmethod
    def for_project(cls, project_id: str) -> list["Task"]:
        return [t for t in cls._registry.values() if t.project_id == project_id]

    @classmethod
    def all(cls) -> list["Task"]:
        return list(cls._registry.values())

    @classmethod
    def clear_registry(cls):
        cls._registry.clear()

    # --- serialisation ---
    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "title": self._title,
            "project_id": self._project_id,
            "assigned_to": self._assigned_to,
            "status": self._status,
            "created_at": self._created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        task = cls(
            title=data["title"],
            project_id=data["project_id"],
            assigned_to=data.get("assigned_to", ""),
            status=data.get("status", "todo"),
            task_id=data["id"],
        )
        task._created_at = data.get("created_at", task._created_at)
        return task

    def __repr__(self) -> str:
        return f"Task(id={self._id!r}, title={self._title!r}, status={self._status!r})"

    def __str__(self) -> str:
        assignee = f" → {self._assigned_to}" if self._assigned_to else ""
        return f"[{self._status.upper()}] {self._title}{assignee}"
