import argparse
import sys

from utils.logger import get_logger

logger = get_logger()

from rich.console import Console

from models.project import Project
from models.task import Task
from models.user import User
from utils.display import print_projects, print_tasks, print_users
from utils.storage import StorageManager

console = Console()


def load_entities(storage):
    raw = storage.load()
    users = [User.from_dict(item) for item in raw["users"]]
    projects = [Project.from_dict(item) for item in raw["projects"]]
    tasks = [Task.from_dict(item) for item in raw["tasks"]]
    return users, projects, tasks


def save_entities(storage, users, projects, tasks):
    storage.save(
        {
            "users": [u.to_dict() for u in users],
            "projects": [p.to_dict() for p in projects],
            "tasks": [t.to_dict() for t in tasks],
        }
    )


def find_user_by_name(users, name):
    return next((u for u in users if u.name.lower() == name.strip().lower()), None)


def find_project_by_title(projects, title):
    return next((p for p in projects if p.title.lower() == title.strip().lower()), None)


def build_parser():
    parser = argparse.ArgumentParser(
        description="Project Management CLI Tool for managing users, projects, and tasks."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Users
    add_user = subparsers.add_parser("add-user", help="Create a new user.")
    add_user.add_argument("--name", required=True, help="Full name of the user.")
    add_user.add_argument("--email", default="", help="Optional email address.")

    subparsers.add_parser("list-users", help="List all users.")

    # Projects
    add_project = subparsers.add_parser(
        "add-project", help="Create a project for a user."
    )
    add_project.add_argument("--user", required=True, help="Owner's user name.")
    add_project.add_argument("--title", required=True, help="Project title.")
    add_project.add_argument("--description", default="", help="Project description.")
    add_project.add_argument("--due", default=None, help="Due date (YYYY-MM-DD).")

    list_projects = subparsers.add_parser(
        "list-projects", help="List all projects or filter by user."
    )
    list_projects.add_argument(
        "--user", default=None, help="Filter by owner user name."
    )

    add_contrib = subparsers.add_parser(
        "add-contributor", help="Add a user as contributor to a project."
    )
    add_contrib.add_argument("--project", required=True, help="Project title.")
    add_contrib.add_argument("--user", required=True, help="Contributor's user name.")

    # Tasks
    add_task = subparsers.add_parser("add-task", help="Add a task to a project.")
    add_task.add_argument("--project", required=True, help="Project title.")
    add_task.add_argument("--title", required=True, help="Task title.")
    add_task.add_argument(
        "--assign", default=None, help="Optional contributor user name."
    )

    list_tasks = subparsers.add_parser(
        "list-tasks", help="List all tasks or filter by project."
    )
    list_tasks.add_argument("--project", default=None, help="Filter by project title.")

    complete_task = subparsers.add_parser(
        "complete-task", help="Mark a task as Completed."
    )
    complete_task.add_argument("--id", type=int, required=True, help="Task ID.")

    return parser


def run_cli(argv=None, db_path="data/db.json"):
    parser = build_parser()
    args = parser.parse_args(argv)
    storage = StorageManager(filepath=db_path)
    users, projects, tasks = load_entities(storage)

    users_by_id = {u.id: u for u in users}
    projects_by_id = {p.id: p for p in projects}

    try:
        if args.command == "add-user":
            if find_user_by_name(users, args.name):
                console.print(f"[red]Error:[/red] User '{args.name}' already exists.")
                return 1
            new_id = StorageManager.next_id([u.to_dict() for u in users])
            user = User(name=args.name, email=args.email, id=new_id)
            users.append(user)
            save_entities(storage, users, projects, tasks)
            console.print(f"[green]Created user:[/green] {user.name} (ID: {user.id})")
            return 0

        elif args.command == "list-users":
            print_users(users)
            return 0

        elif args.command == "add-project":
            owner = find_user_by_name(users, args.user)
            if not owner:
                console.print(f"[red]Error:[/red] User '{args.user}' not found.")
                return 1
            if find_project_by_title(projects, args.title):
                console.print(
                    f"[red]Error:[/red] Project '{args.title}' already exists."
                )
                return 1
            new_id = StorageManager.next_id([p.to_dict() for p in projects])
            project = Project(
                title=args.title,
                user_id=owner.id,
                description=args.description,
                due_date=args.due,
                id=new_id,
            )
            projects.append(project)
            save_entities(storage, users, projects, tasks)
            console.print(
                f"[green]Created project:[/green] '{project.title}' for {owner.name} (ID: {project.id})"
            )
            return 0

        elif args.command == "list-projects":
            if args.user:
                owner = find_user_by_name(users, args.user)
                if not owner:
                    console.print(f"[red]Error:[/red] User '{args.user}' not found.")
                    return 1
                filtered = [p for p in projects if p.user_id == owner.id]
                print_projects(filtered, users_by_id)
            else:
                print_projects(projects, users_by_id)
            return 0

        elif args.command == "add-contributor":
            project = find_project_by_title(projects, args.project)
            user = find_user_by_name(users, args.user)
            if not project:
                console.print(f"[red]Error:[/red] Project '{args.project}' not found.")
                return 1
            if not user:
                console.print(f"[red]Error:[/red] User '{args.user}' not found.")
                return 1
            project.add_contributor(user.id)
            save_entities(storage, users, projects, tasks)
            console.print(
                f"[green]Added contributor:[/green] {user.name} -> '{project.title}'"
            )
            return 0

        elif args.command == "add-task":
            project = find_project_by_title(projects, args.project)
            if not project:
                console.print(f"[red]Error:[/red] Project '{args.project}' not found.")
                return 1
            contributor_ids = []
            if args.assign:
                assignee = find_user_by_name(users, args.assign)
                if not assignee:
                    console.print(f"[red]Error:[/red] User '{args.assign}' not found.")
                    return 1
                contributor_ids.append(assignee.id)
            new_id = StorageManager.next_id([t.to_dict() for t in tasks])
            task = Task(
                title=args.title,
                project_id=project.id,
                contributor_ids=contributor_ids,
                id=new_id,
            )
            tasks.append(task)
            save_entities(storage, users, projects, tasks)
            console.print(
                f"[green]Created task:[/green] '{task.title}' under '{project.title}' (ID: {task.id})"
            )
            return 0

        elif args.command == "list-tasks":
            if args.project:
                project = find_project_by_title(projects, args.project)
                if not project:
                    console.print(
                        f"[red]Error:[/red] Project '{args.project}' not found."
                    )
                    return 1
                filtered = [t for t in tasks if t.project_id == project.id]
                print_tasks(filtered, projects_by_id, users_by_id)
            else:
                print_tasks(tasks, projects_by_id, users_by_id)
            return 0

        elif args.command == "complete-task":
            task = next((t for t in tasks if t.id == args.id), None)
            if not task:
                console.print(f"[red]Error:[/red] Task ID {args.id} not found.")
                return 1
            task.mark_complete()
            save_entities(storage, users, projects, tasks)
            console.print(
                f"[green]Completed task:[/green] '{task.title}' (ID: {task.id})"
            )
            return 0

    except ValueError as err:
        console.print(f"[red]Validation Error:[/red] {err}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(run_cli())
