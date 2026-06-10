"""Rich-powered display helpers for consistent CLI output."""

from rich.console import Console
from rich.table import Table
from rich import box
from rich.panel import Panel
from rich.text import Text

console = Console()


class Display:
    """Namespace of static methods for printing users, projects, and tasks."""

    @staticmethod
    def success(msg: str):
        console.print(f"[bold green]✔[/] {msg}")

    @staticmethod
    def error(msg: str):
        console.print(f"[bold red]✘[/] {msg}")

    @staticmethod
    def warning(msg: str):
        console.print(f"[bold yellow]⚠[/] {msg}")

    @staticmethod
    def info(msg: str):
        console.print(f"[bold cyan]ℹ[/] {msg}")

    @staticmethod
    def users_table(users: list) -> None:
        if not users:
            Display.warning("No users found.")
            return
        table = Table(title="Users", box=box.ROUNDED, highlight=True)
        table.add_column("#", style="dim", width=4)
        table.add_column("Name", style="bold cyan")
        table.add_column("Email", style="green")
        table.add_column("ID", style="dim")
        table.add_column("Created", style="dim")

        for i, u in enumerate(users, 1):
            table.add_row(
                str(i),
                u.name,
                u.email,
                u.id[:8] + "…",
                u.created_at[:10],
            )
        console.print(table)

    @staticmethod
    def projects_table(projects: list) -> None:
        if not projects:
            Display.warning("No projects found.")
            return
        table = Table(title="Projects", box=box.ROUNDED, highlight=True)
        table.add_column("#", style="dim", width=4)
        table.add_column("Title", style="bold magenta")
        table.add_column("Description", max_width=30)
        table.add_column("Due Date", style="yellow")
        table.add_column("Tasks", justify="right")
        table.add_column("Progress", justify="right")
        table.add_column("ID", style="dim")

        for i, p in enumerate(projects, 1):
            tasks = p.tasks
            rate = p.completion_rate()
            bar = _progress_bar(rate)
            table.add_row(
                str(i),
                p.title,
                p.description or "—",
                p.due_date or "—",
                str(len(tasks)),
                bar,
                p.id[:8] + "…",
            )
        console.print(table)

    @staticmethod
    def tasks_table(tasks: list, project_title: str = "") -> None:
        title = f"Tasks — {project_title}" if project_title else "Tasks"
        if not tasks:
            Display.warning(f"No tasks found{' for ' + project_title if project_title else ''}.")
            return
        table = Table(title=title, box=box.ROUNDED, highlight=True)
        table.add_column("#", style="dim", width=4)
        table.add_column("Title", style="bold white")
        table.add_column("Status", justify="center")
        table.add_column("Assigned To", style="cyan")
        table.add_column("Created", style="dim")

        for i, t in enumerate(tasks, 1):
            status_style = _status_style(t.status)
            table.add_row(
                str(i),
                t.title,
                Text(t.status.upper(), style=status_style),
                t.assigned_to or "—",
                t.created_at[:10],
            )
        console.print(table)

    @staticmethod
    def project_detail(project, owner_name: str = "") -> None:
        """Print a single project with all its tasks as a Panel."""
        tasks = project.tasks
        rate = project.completion_rate()
        header = (
            f"[bold magenta]{project.title}[/]\n"
            f"[dim]Owner:[/] {owner_name or project.user_id}  "
            f"[dim]Due:[/] {project.due_date or '—'}  "
            f"[dim]Progress:[/] {_progress_bar(rate)} {int(rate * 100)}%"
        )
        if project.description:
            header += f"\n[italic]{project.description}[/]"

        lines = [header, ""]
        if tasks:
            for t in tasks:
                icon = "✔" if t.status == "done" else ("⟳" if t.status == "in-progress" else "○")
                style = _status_style(t.status)
                assigned = f" [dim]→ {t.assigned_to}[/]" if t.assigned_to else ""
                lines.append(f"  [{style}]{icon}[/] {t.title}{assigned}")
        else:
            lines.append("  [dim]No tasks yet.[/]")

        panel = Panel("\n".join(lines), border_style="magenta", expand=False)
        console.print(panel)


def _progress_bar(rate: float, width: int = 10) -> str:
    filled = int(rate * width)
    bar = "█" * filled + "░" * (width - filled)
    colour = "green" if rate == 1.0 else ("yellow" if rate >= 0.5 else "red")
    return f"[{colour}]{bar}[/]"


def _status_style(status: str) -> str:
    return {"todo": "dim", "in-progress": "yellow", "done": "green"}.get(status, "white")
