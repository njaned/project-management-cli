from rich.console import Console
from rich.table import Table

console = Console()


def print_users(users):
    if not users:
        console.print("[yellow]No users found.[/yellow]")
        return

    table = Table(title="Users")
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Name", style="bold white")
    table.add_column("Email", style="dim")

    for user in users:
        table.add_row(str(user.id), user.name, user.email or "-")
    console.print(table)


def print_projects(projects, users_by_id):
    if not projects:
        console.print("[yellow]No projects found.[/yellow]")
        return

    table = Table(title="Projects")
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Title", style="bold white")
    table.add_column("Owner", style="green")
    table.add_column("Due Date", style="magenta")
    table.add_column("Contributors", style="dim")

    for project in projects:
        owner = users_by_id.get(project.user_id)
        owner_name = owner.name if owner else f"User #{project.user_id}"
        contrib_names = [
            users_by_id[uid].name
            for uid in project.contributor_ids
            if uid in users_by_id
        ]
        table.add_row(
            str(project.id),
            project.title,
            owner_name,
            project.due_date or "-",
            ", ".join(contrib_names) if contrib_names else "-",
        )
    console.print(table)


def print_tasks(tasks, projects_by_id, users_by_id):
    if not tasks:
        console.print("[yellow]No tasks found.[/yellow]")
        return

    table = Table(title="Tasks")
    table.add_column("ID", style="cyan", justify="right")
    table.add_column("Title", style="bold white")
    table.add_column("Project", style="green")
    table.add_column("Status")
    table.add_column("Contributors", style="dim")

    for task in tasks:
        project = projects_by_id.get(task.project_id)
        project_title = project.title if project else f"Project #{task.project_id}"
        status_style = "green" if task.status == "Completed" else "yellow"
        contrib_names = [
            users_by_id[uid].name for uid in task.contributor_ids if uid in users_by_id
        ]
        table.add_row(
            str(task.id),
            task.title,
            project_title,
            f"[{status_style}]{task.status}[/{status_style}]",
            ", ".join(contrib_names) if contrib_names else "-",
        )
    console.print(table)
