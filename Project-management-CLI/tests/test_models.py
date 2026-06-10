"""Unit tests for User, Project, and Task model classes."""

import pytest
import sys
import os

# Ensure project root is on path when tests are run directly
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models import User, Project, Task


@pytest.fixture(autouse=True)
def clear_registries():
    """Reset all in-memory registries before each test to isolate state."""
    User.clear_registry()
    Project.clear_registry()
    Task.clear_registry()
    yield
    User.clear_registry()
    Project.clear_registry()
    Task.clear_registry()


# ---------------------------------------------------------------------------
# User tests
# ---------------------------------------------------------------------------

class TestUser:
    def test_create_user(self):
        user = User(name="Alice", email="alice@test.com")
        assert user.name == "Alice"
        assert user.email == "alice@test.com"
        assert user.id is not None

    def test_name_strips_whitespace(self):
        user = User(name="  Bob  ", email="bob@test.com")
        assert user.name == "Bob"

    def test_empty_name_raises(self):
        with pytest.raises(ValueError):
            User(name="   ", email="x@x.com")

    def test_get_by_name_case_insensitive(self):
        user = User(name="Charlie", email="c@test.com")
        assert User.get_by_name("charlie") is user
        assert User.get_by_name("CHARLIE") is user

    def test_get_by_id(self):
        user = User(name="Diana", email="d@test.com")
        assert User.get_by_id(user.id) is user

    def test_all_returns_all_users(self):
        u1 = User(name="Eve", email="e@test.com")
        u2 = User(name="Frank", email="f@test.com")
        all_users = User.all()
        assert u1 in all_users
        assert u2 in all_users

    def test_to_dict_and_from_dict_roundtrip(self):
        user = User(name="Grace", email="g@test.com")
        data = user.to_dict()
        User.clear_registry()
        restored = User.from_dict(data)
        assert restored.name == "Grace"
        assert restored.email == "g@test.com"
        assert restored.id == user.id

    def test_str_representation(self):
        user = User(name="Hank", email="h@test.com")
        assert "Hank" in str(user)
        assert "h@test.com" in str(user)

    def test_email_setter(self):
        user = User(name="Iris", email="old@test.com")
        user.email = "new@test.com"
        assert user.email == "new@test.com"


# ---------------------------------------------------------------------------
# Project tests
# ---------------------------------------------------------------------------

class TestProject:
    def setup_method(self):
        self.user = User(name="Owner", email="owner@test.com")

    def test_create_project(self):
        proj = Project(title="Alpha", user_id=self.user.id)
        assert proj.title == "Alpha"
        assert proj.user_id == self.user.id

    def test_empty_title_raises(self):
        with pytest.raises(ValueError):
            Project(title="", user_id=self.user.id)

    def test_get_by_title_case_insensitive(self):
        proj = Project(title="Beta", user_id=self.user.id)
        assert Project.get_by_title("beta") is proj
        assert Project.get_by_title("BETA") is proj

    def test_for_user_returns_only_their_projects(self):
        other = User(name="Other", email="other@test.com")
        p1 = Project(title="P1", user_id=self.user.id)
        Project(title="P2", user_id=other.id)
        assert Project.for_user(self.user.id) == [p1]

    def test_add_task_creates_task(self):
        proj = Project(title="Gamma", user_id=self.user.id)
        task = proj.add_task(title="First Task")
        assert task.project_id == proj.id
        assert task in proj.tasks

    def test_completion_rate_no_tasks(self):
        proj = Project(title="Empty", user_id=self.user.id)
        assert proj.completion_rate() == 0.0

    def test_completion_rate_partial(self):
        proj = Project(title="Partial", user_id=self.user.id)
        t1 = proj.add_task("T1")
        t2 = proj.add_task("T2")
        t1.mark_complete()
        assert proj.completion_rate() == 0.5

    def test_completion_rate_full(self):
        proj = Project(title="Full", user_id=self.user.id)
        t = proj.add_task("T")
        t.mark_complete()
        assert proj.completion_rate() == 1.0

    def test_to_dict_from_dict_roundtrip(self):
        proj = Project(title="Delta", user_id=self.user.id, description="desc", due_date="2026-12-31")
        data = proj.to_dict()
        Project.clear_registry()
        restored = Project.from_dict(data)
        assert restored.title == "Delta"
        assert restored.description == "desc"
        assert restored.due_date == "2026-12-31"

    def test_update_description(self):
        proj = Project(title="Epsilon", user_id=self.user.id)
        proj.description = "new desc"
        assert proj.description == "new desc"

    def test_description_strips_whitespace(self):
        proj = Project(title="Zeta", user_id=self.user.id)
        proj.description = "  spaced  "
        assert proj.description == "spaced"


# ---------------------------------------------------------------------------
# Task tests
# ---------------------------------------------------------------------------

class TestTask:
    def setup_method(self):
        self.user = User(name="Tasker", email="t@test.com")
        self.proj = Project(title="TaskProj", user_id=self.user.id)

    def test_create_task_defaults(self):
        task = self.proj.add_task("My Task")
        assert task.title == "My Task"
        assert task.status == "todo"
        assert task.assigned_to == ""

    def test_invalid_status_raises(self):
        with pytest.raises(ValueError):
            Task(title="Bad", project_id=self.proj.id, status="unknown")

    def test_mark_complete(self):
        task = self.proj.add_task("T1")
        task.mark_complete()
        assert task.status == "done"

    def test_mark_in_progress(self):
        task = self.proj.add_task("T2")
        task.mark_in_progress()
        assert task.status == "in-progress"

    def test_status_setter_valid(self):
        task = self.proj.add_task("T3")
        task.status = "in-progress"
        assert task.status == "in-progress"

    def test_status_setter_invalid(self):
        task = self.proj.add_task("T4")
        with pytest.raises(ValueError):
            task.status = "flying"

    def test_assigned_to_setter(self):
        task = self.proj.add_task("T5")
        task.assigned_to = "Alice"
        assert task.assigned_to == "Alice"

    def test_for_project_isolation(self):
        other_proj = Project(title="OtherP", user_id=self.user.id)
        t1 = self.proj.add_task("Mine")
        other_proj.add_task("Theirs")
        assert Task.for_project(self.proj.id) == [t1]

    def test_to_dict_from_dict_roundtrip(self):
        task = self.proj.add_task("Roundtrip", assigned_to="Bob", status="in-progress")
        data = task.to_dict()
        Task.clear_registry()
        restored = Task.from_dict(data)
        assert restored.title == "Roundtrip"
        assert restored.assigned_to == "Bob"
        assert restored.status == "in-progress"

    def test_empty_title_raises(self):
        with pytest.raises(ValueError):
            Task(title="  ", project_id=self.proj.id)

    def test_str_representation(self):
        task = self.proj.add_task("ShowMe")
        s = str(task)
        assert "ShowMe" in s
        assert "TODO" in s
