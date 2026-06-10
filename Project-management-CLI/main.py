#!/usr/bin/env python3
"""
Project Management CLI — main entry point.

Usage examples:
    python main.py add-user    --name "Alex" --email "alex@dev.io"
    python main.py list-users
    python main.py add-project --user "Alex" --title "My App" --due-date 2026-12-31
    python main.py list-projects --user "Alex"
    python main.py add-task    --project "My App" --title "Setup repo" --assigned-to "Alex"
    python main.py list-tasks  --project "My App"
    python main.py complete-task --project "My App" --task "Setup repo"
    python main.py update-task --project "My App" --task "Setup repo" --status in-progress
    python main.py update-project --title "My App" --description "New description"
    python main.py delete-task --project "My App" --task "Setup repo"
    python main.py delete-project --title "My App"
    python main.py delete-user --name "Alex"
    python main.py project-detail --title "My App"
"""

import argparse
import sys

from models import User, Project, Task
from utils import FileIO, Display, validate_date, validate_email, validate_status


# ---------------------------------------------------------------------------
# Data persistence helpers
# ---------------------------------------------------------------------------

def _load_all():
    """Populate in-memory registries from JSON files."""
    User.clear_registry()
    Project.clear_registry()
    Task.clear_registry()

    for data in FileIO.load("users"):
        User.from_dict(data)

    for data in FileIO.load("projects"):
        Project.from_dict(data)

    for data in FileIO.load("tasks"):
        Task.from_dict(data)


def _save_all():
    """Flush all in-memory registries back to JSON files."""
    FileIO.save("users", [u.to_dict() for u in User.all()])
    FileIO.save("projects", [p.to_dict() for p in Project.all()])
    FileIO.save("tasks", [t.to_dict() for t in Task.all()])


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------

def cmd_add_user(args):
    try:
        email = validate_email(args.email)
    except ValueError as exc:
        Display.error(str(exc))
        sys.exit(1)

    # Prevent duplicate names (case-insensitive)
    if User.get_by_name(args.name):
        Display.error(f"User '{args.name}' already exists.")
        sys.exit(1)

    user = User(name=args.name, email=email)
    _save_all()
    Display.success(f"User '{user.name}' created with ID {user.id[:8]}…")


def cmd_list_users(_args):
    Display.users_table(User.all())


def cmd_delete_user(args):
    user = User.get_by_name(args.name)
    if not user:
        Display.error(f"User '{args.name}' not found.")
        sys.exit(1)

    # Cascade: remove user's projects and their tasks
    projects = Project.for_user(user.id)
    for proj in projects:
        for task in proj.tasks:
            Task._registry.pop(task.id, None)
        Project._registry.pop(proj.id, None)

    User._registry.pop(user.id, None)
    _save_all()
    Display.success(
        f"Deleted user '{user.name}' and {len(projects)} project(s)."
    )


def cmd_add_project(args):
    user = User.get_by_name(args.user)
    if not user:
        Display.error(f"User '{args.user}' not found. Create the user first.")
        sys.exit(1)

    if Project.get_by_title(args.title):
        Display.error(f"Project '{args.title}' already exists.")
        sys.exit(1)

    due = ""
    if args.due_date:
        try:
            due = validate_date(args.due_date)
        except ValueError as exc:
            Display.error(str(exc))
            sys.exit(1)

    proj = Project(
        title=args.title,
        user_id=user.id,
        description=args.description or "",
        due_date=due,
    )
    _save_all()
    Display.success(f"Project '{proj.title}' added to {user.name}.")


def cmd_list_projects(args):
    if args.user:
        user = User.get_by_name(args.user)
        if not user:
            Display.error(f"User '{args.user}' not found.")
            sys.exit(1)
        projects = Project.for_user(user.id)
        Display.info(f"Projects for {user.name}:")
        Display.projects_table(projects)
    else:
        Display.projects_table(Project.all())


def cmd_update_project(args):
    proj = Project.get_by_title(args.title)
    if not proj:
        Display.error(f"Project '{args.title}' not found.")
        sys.exit(1)

    changed = []
    if args.description is not None:
        proj.description = args.description
        changed.append("description")
    if args.due_date is not None:
        try:
            proj.due_date = validate_date(args.due_date)
        except ValueError as exc:
            Display.error(str(exc))
            sys.exit(1)
        changed.append("due_date")
    if args.new_title is not None:
        if Project.get_by_title(args.new_title):
            Display.error(f"A project named '{args.new_title}' already exists.")
            sys.exit(1)
        proj.title = args.new_title
        changed.append("title")

    if not changed:
        Display.warning("Nothing to update. Provide --description, --due-date, or --new-title.")
        return

    _save_all()
    Display.success(f"Project updated — fields changed: {', '.join(changed)}.")


def cmd_delete_project(args):
    proj = Project.get_by_title(args.title)
    if not proj:
        Display.error(f"Project '{args.title}' not found.")
        sys.exit(1)

    task_count = len(proj.tasks)
    for task in proj.tasks:
        Task._registry.pop(task.id, None)
    Project._registry.pop(proj.id, None)
    _save_all()
    Display.success(f"Deleted project '{proj.title}' and {task_count} task(s).")


def cmd_project_detail(args):
    proj = Project.get_by_title(args.title)
    if not proj:
        Display.error(f"Project '{args.title}' not found.")
        sys.exit(1)
    user = User.get_by_id(proj.user_id)
    owner_name = user.name if user else proj.user_id
    Display.project_detail(proj, owner_name=owner_name)


def cmd_add_task(args):
    proj = Project.get_by_title(args.project)
    if not proj:
        Display.error(f"Project '{args.project}' not found.")
        sys.exit(1)

    if proj.get_task_by_title(args.title):
        Display.error(f"Task '{args.title}' already exists in project '{args.project}'.")
        sys.exit(1)

    status = "todo"
    if args.status:
        try:
            status = validate_status(args.status)
        except ValueError as exc:
            Display.error(str(exc))
            sys.exit(1)

    task = proj.add_task(
        title=args.title,
        assigned_to=args.assigned_to or "",
        status=status,
    )
    _save_all()
    Display.success(f"Task '{task.title}' added to '{proj.title}'.")


def cmd_list_tasks(args):
    proj = Project.get_by_title(args.project)
    if not proj:
        Display.error(f"Project '{args.project}' not found.")
        sys.exit(1)
    Display.tasks_table(proj.tasks, project_title=proj.title)


def cmd_complete_task(args):
    proj = Project.get_by_title(args.project)
    if not proj:
        Display.error(f"Project '{args.project}' not found.")
        sys.exit(1)
    task = proj.get_task_by_title(args.task)
    if not task:
        Display.error(f"Task '{args.task}' not found in project '{args.project}'.")
        sys.exit(1)
    task.mark_complete()
    _save_all()
    Display.success(f"Task '{task.title}' marked as done. {_congrats(proj)}")


def cmd_update_task(args):
    proj = Project.get_by_title(args.project)
    if not proj:
        Display.error(f"Project '{args.project}' not found.")
        sys.exit(1)
    task = proj.get_task_by_title(args.task)
    if not task:
        Display.error(f"Task '{args.task}' not found in project '{args.project}'.")
        sys.exit(1)

    changed = []
    if args.status is not None:
        try:
            task.status = validate_status(args.status)
        except ValueError as exc:
            Display.error(str(exc))
            sys.exit(1)
        changed.append("status")
    if args.assigned_to is not None:
        task.assigned_to = args.assigned_to
        changed.append("assigned_to")
    if args.new_title is not None:
        task.title = args.new_title
        changed.append("title")

    if not changed:
        Display.warning(
            "Nothing to update. Provide --status, --assigned-to, or --new-title."
        )
        return

    _save_all()
    Display.success(f"Task updated — fields changed: {', '.join(changed)}.")


def cmd_delete_task(args):
    proj = Project.get_by_title(args.project)
    if not proj:
        Display.error(f"Project '{args.project}' not found.")
        sys.exit(1)
    task = proj.get_task_by_title(args.task)
    if not task:
        Display.error(f"Task '{args.task}' not found in project '{args.project}'.")
        sys.exit(1)
    Task._registry.pop(task.id, None)
    _save_all()
    Display.success(f"Deleted task '{task.title}' from '{proj.title}'.")


def _congrats(proj) -> str:
    rate = proj.completion_rate()
    if rate == 1.0:
        return f"[bold green]All {len(proj.tasks)} tasks complete![/]"
    return f"{int(rate * 100)}% of project done."


# ---------------------------------------------------------------------------
# Argument parser setup
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="projmgr",
        description="Project Management CLI — manage users, projects, and tasks.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python main.py add-user --name Alex --email alex@dev.io\n"
            "  python main.py add-project --user Alex --title 'My App' --due-date 2026-12-31\n"
            "  python main.py add-task --project 'My App' --title 'Setup repo'\n"
            "  python main.py complete-task --project 'My App' --task 'Setup repo'\n"
        ),
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")
    sub.required = True

    # --- users ---
    p_add_user = sub.add_parser("add-user", help="Create a new user")
    p_add_user.add_argument("--name", required=True, help="User's full name")
    p_add_user.add_argument("--email", required=True, help="User's email address")

    sub.add_parser("list-users", help="List all users")

    p_del_user = sub.add_parser("delete-user", help="Delete a user and all their projects")
    p_del_user.add_argument("--name", required=True, help="User's name")

    # --- projects ---
    p_add_proj = sub.add_parser("add-project", help="Create a project for a user")
    p_add_proj.add_argument("--user", required=True, help="Owner's name")
    p_add_proj.add_argument("--title", required=True, help="Project title")
    p_add_proj.add_argument("--description", default="", help="Short description")
    p_add_proj.add_argument("--due-date", dest="due_date", default="", help="Due date (YYYY-MM-DD)")

    p_list_proj = sub.add_parser("list-projects", help="List projects (all or by user)")
    p_list_proj.add_argument("--user", default="", help="Filter by user name")

    p_upd_proj = sub.add_parser("update-project", help="Update project metadata")
    p_upd_proj.add_argument("--title", required=True, help="Current project title")
    p_upd_proj.add_argument("--new-title", dest="new_title", default=None)
    p_upd_proj.add_argument("--description", default=None)
    p_upd_proj.add_argument("--due-date", dest="due_date", default=None)

    p_del_proj = sub.add_parser("delete-project", help="Delete a project and all its tasks")
    p_del_proj.add_argument("--title", required=True)

    p_detail = sub.add_parser("project-detail", help="Show full project with task list")
    p_detail.add_argument("--title", required=True)

    # --- tasks ---
    p_add_task = sub.add_parser("add-task", help="Add a task to a project")
    p_add_task.add_argument("--project", required=True, help="Project title")
    p_add_task.add_argument("--title", required=True, help="Task title")
    p_add_task.add_argument("--assigned-to", dest="assigned_to", default="")
    p_add_task.add_argument("--status", default="todo", choices=["todo", "in-progress", "done"])

    p_list_task = sub.add_parser("list-tasks", help="List tasks for a project")
    p_list_task.add_argument("--project", required=True)

    p_done = sub.add_parser("complete-task", help="Mark a task as done")
    p_done.add_argument("--project", required=True)
    p_done.add_argument("--task", required=True, help="Task title")

    p_upd_task = sub.add_parser("update-task", help="Update a task")
    p_upd_task.add_argument("--project", required=True)
    p_upd_task.add_argument("--task", required=True, help="Current task title")
    p_upd_task.add_argument("--new-title", dest="new_title", default=None)
    p_upd_task.add_argument("--status", default=None, choices=["todo", "in-progress", "done"])
    p_upd_task.add_argument("--assigned-to", dest="assigned_to", default=None)

    p_del_task = sub.add_parser("delete-task", help="Remove a task from a project")
    p_del_task.add_argument("--project", required=True)
    p_del_task.add_argument("--task", required=True)

    return parser


_COMMAND_HANDLERS = {
    "add-user": cmd_add_user,
    "list-users": cmd_list_users,
    "delete-user": cmd_delete_user,
    "add-project": cmd_add_project,
    "list-projects": cmd_list_projects,
    "update-project": cmd_update_project,
    "delete-project": cmd_delete_project,
    "project-detail": cmd_project_detail,
    "add-task": cmd_add_task,
    "list-tasks": cmd_list_tasks,
    "complete-task": cmd_complete_task,
    "update-task": cmd_update_task,
    "delete-task": cmd_delete_task,
}


def main():
    parser = build_parser()
    args = parser.parse_args()

    _load_all()

    handler = _COMMAND_HANDLERS.get(args.command)
    if handler is None:
        Display.error(f"Unknown command: {args.command!r}")
        parser.print_help()
        sys.exit(1)

    handler(args)


if __name__ == "__main__":
    main()
