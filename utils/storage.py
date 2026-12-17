import json
import os

DEFAULT_DB_PATH = os.path.join("data", "db.json")


class StorageManager:
    def __init__(self, filepath=DEFAULT_DB_PATH):
        self.filepath = filepath

    def _empty_state(self):
        return {
            "users": [],
            "projects": [],
            "tasks": [],
        }

    def load(self):
        """Load data from JSON file, returning empty collections on first run or error."""
        if not os.path.exists(self.filepath):
            return self._empty_state()

        try:
            with open(self.filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
                if not isinstance(data, dict):
                    return self._empty_state()
                return {
                    "users": data.get("users", []),
                    "projects": data.get("projects", []),
                    "tasks": data.get("tasks", []),
                }
        except (json.JSONDecodeError, OSError):
            return self._empty_state()

    def save(self, data):
        """Persist the full data dictionary to JSON, creating parent folders if needed."""
        parent_dir = os.path.dirname(self.filepath)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        with open(self.filepath, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

    @staticmethod
    def next_id(items):
        """Return the next auto-incrementing integer ID for a list of dicts."""
        if not items:
            return 1
        return max(item.get("id", 0) for item in items) + 1
