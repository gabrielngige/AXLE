"""Integration tests for CLI commands via main.py argument parsing."""

import pytest
import sys
import os
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models import User, Project, Task
from main import build_parser, _load_all, _save_all
import main as cli_module


@pytest.fixture(autouse=True)
def isolated_state(tmp_path, monkeypatch):
    """
    Each test gets clean in-memory registries and a tmp data directory
    so no real files are read or written.
    """
    User.clear_registry()
    Project.clear_registry()
    Task.clear_registry()

    # Redirect FileIO to a temp directory
    import utils.file_io as fio
    monkeypatch.setattr(fio, "DATA_DIR", tmp_path)
    fio._FILES["users"] = tmp_path / "users.json"
    fio._FILES["projects"] = tmp_path / "projects.json"
    fio._FILES["tasks"] = tmp_path / "tasks.json"

    yield

    User.clear_registry()
    Project.clear_registry()
    Task.clear_registry()


def _run(*args):
    """Parse and execute a CLI command given as positional strings."""
    parser = build_parser()
    parsed = parser.parse_args(list(args))
    handler = cli_module._COMMAND_HANDLERS[parsed.command]
    handler(parsed)


# ---------------------------------------------------------------------------
# add-user / list-users / delete-user
# ---------------------------------------------------------------------------

class TestUserCommands:
    def test_add_user(self):
        _run("add-user", "--name", "Alice", "--email", "alice@test.com")
        assert User.get_by_name("Alice") is not None

    def test_add_user_invalid_email_exits(self):
        with pytest.raises(SystemExit):
            _run("add-user", "--name", "Bob", "--email", "not-an-email")

    def test_add_user_duplicate_name_exits(self):
        _run("add-user", "--name", "Charlie", "--email", "c@test.com")
        with pytest.raises(SystemExit):
            _run("add-user", "--name", "Charlie", "--email", "c2@test.com")

    def test_list_users_no_crash(self):
        _run("add-user", "--name", "Dave", "--email", "d@test.com")
        _run("list-users")  # Should not raise

    def test_delete_user_cascades_projects(self):
        _run("add-user", "--name", "Eve", "--email", "e@test.com")
        _run("add-project", "--user", "Eve", "--title", "EveProj")
        _run("delete-user", "--name", "Eve")
        assert User.get_by_name("Eve") is None
        assert Project.get_by_title("EveProj") is None

    def test_delete_nonexistent_user_exits(self):
        with pytest.raises(SystemExit):
            _run("delete-user", "--name", "Ghost")


# ---------------------------------------------------------------------------
# add-project / list-projects / update-project / delete-project
# ---------------------------------------------------------------------------

class TestProjectCommands:
    def setup_method(self):
        User.clear_registry()
        Project.clear_registry()
        Task.clear_registry()
        _run("add-user", "--name", "Frank", "--email", "f@test.com")

    def test_add_project(self):
        _run("add-project", "--user", "Frank", "--title", "Franks App")
        assert Project.get_by_title("Franks App") is not None

    def test_add_project_unknown_user_exits(self):
        with pytest.raises(SystemExit):
            _run("add-project", "--user", "Nobody", "--title", "Orphan")

    def test_add_project_duplicate_title_exits(self):
        _run("add-project", "--user", "Frank", "--title", "Dup")
        with pytest.raises(SystemExit):
            _run("add-project", "--user", "Frank", "--title", "Dup")

    def test_add_project_bad_due_date_exits(self):
        with pytest.raises(SystemExit):
            _run("add-project", "--user", "Frank", "--title", "Bad Date", "--due-date", "31/12/2026")

    def test_update_project_description(self):
        _run("add-project", "--user", "Frank", "--title", "ToUpdate")
        _run("update-project", "--title", "ToUpdate", "--description", "New desc")
        proj = Project.get_by_title("ToUpdate")
        assert proj.description == "New desc"

    def test_update_project_rename(self):
        _run("add-project", "--user", "Frank", "--title", "OldName")
        _run("update-project", "--title", "OldName", "--new-title", "NewName")
        assert Project.get_by_title("NewName") is not None
        assert Project.get_by_title("OldName") is None

    def test_delete_project(self):
        _run("add-project", "--user", "Frank", "--title", "ToDelete")
        _run("delete-project", "--title", "ToDelete")
        assert Project.get_by_title("ToDelete") is None

    def test_delete_project_cascades_tasks(self):
        _run("add-project", "--user", "Frank", "--title", "HasTasks")
        _run("add-task", "--project", "HasTasks", "--title", "T1")
        _run("delete-project", "--title", "HasTasks")
        assert not Task.all()

    def test_list_projects_by_user(self):
        _run("add-project", "--user", "Frank", "--title", "FrankOnly")
        _run("list-projects", "--user", "Frank")  # No crash

    def test_list_projects_unknown_user_exits(self):
        with pytest.raises(SystemExit):
            _run("list-projects", "--user", "NoOne")


# ---------------------------------------------------------------------------
# add-task / list-tasks / complete-task / update-task / delete-task
# ---------------------------------------------------------------------------

class TestTaskCommands:
    def setup_method(self):
        User.clear_registry()
        Project.clear_registry()
        Task.clear_registry()
        _run("add-user", "--name", "Grace", "--email", "g@test.com")
        _run("add-project", "--user", "Grace", "--title", "GraceProj")

    def test_add_task(self):
        _run("add-task", "--project", "GraceProj", "--title", "First Task")
        proj = Project.get_by_title("GraceProj")
        assert proj.get_task_by_title("First Task") is not None

    def test_add_task_unknown_project_exits(self):
        with pytest.raises(SystemExit):
            _run("add-task", "--project", "Ghost", "--title", "T")

    def test_add_task_duplicate_exits(self):
        _run("add-task", "--project", "GraceProj", "--title", "Dup Task")
        with pytest.raises(SystemExit):
            _run("add-task", "--project", "GraceProj", "--title", "Dup Task")

    def test_complete_task(self):
        _run("add-task", "--project", "GraceProj", "--title", "Complete Me")
        _run("complete-task", "--project", "GraceProj", "--task", "Complete Me")
        proj = Project.get_by_title("GraceProj")
        task = proj.get_task_by_title("Complete Me")
        assert task.status == "done"

    def test_update_task_status(self):
        _run("add-task", "--project", "GraceProj", "--title", "In Progress")
        _run("update-task", "--project", "GraceProj", "--task", "In Progress", "--status", "in-progress")
        proj = Project.get_by_title("GraceProj")
        assert proj.get_task_by_title("In Progress").status == "in-progress"

    def test_update_task_assigned_to(self):
        _run("add-task", "--project", "GraceProj", "--title", "Assign Me")
        _run("update-task", "--project", "GraceProj", "--task", "Assign Me", "--assigned-to", "Bob")
        proj = Project.get_by_title("GraceProj")
        assert proj.get_task_by_title("Assign Me").assigned_to == "Bob"

    def test_delete_task(self):
        _run("add-task", "--project", "GraceProj", "--title", "Delete Me")
        _run("delete-task", "--project", "GraceProj", "--task", "Delete Me")
        proj = Project.get_by_title("GraceProj")
        assert proj.get_task_by_title("Delete Me") is None

    def test_complete_unknown_task_exits(self):
        with pytest.raises(SystemExit):
            _run("complete-task", "--project", "GraceProj", "--task", "Ghost Task")

    def test_list_tasks_unknown_project_exits(self):
        with pytest.raises(SystemExit):
            _run("list-tasks", "--project", "Ghost")


# ---------------------------------------------------------------------------
# Persistence round-trip
# ---------------------------------------------------------------------------

class TestPersistence:
    def test_save_and_reload(self):
        _run("add-user", "--name", "Hank", "--email", "h@test.com")
        _run("add-project", "--user", "Hank", "--title", "SaveTest")
        _run("add-task", "--project", "SaveTest", "--title", "Persist Me")

        # Simulate a fresh process: clear registries, reload from disk
        User.clear_registry()
        Project.clear_registry()
        Task.clear_registry()
        _load_all()

        assert User.get_by_name("Hank") is not None
        proj = Project.get_by_title("SaveTest")
        assert proj is not None
        assert proj.get_task_by_title("Persist Me") is not None
