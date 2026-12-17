# Project Management CLI Tool

A modular Python Command-Line Interface (CLI) application for managing users, projects, and tasks with JSON persistence, `rich` terminal tables, and `python-dateutil` validation.

## Features
- **Users:** Create and list users (`add-user`, `list-users`).
- **Projects:** Create projects linked to owners, filter by user, validate due dates, and assign contributors (`add-project`, `list-projects`, `add-contributor`).
- **Tasks:** Add tasks to projects, assign contributors, list tasks, and mark tasks complete (`add-task`, `list-tasks`, `complete-task`).
- **Persistence:** Defensive JSON File I/O (`data/db.json`) with automatic directory creation and error handling.

## Setup
```bash
pipenv install --dev