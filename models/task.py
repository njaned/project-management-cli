from models.base import BaseModel


class Task(BaseModel):
    VALID_STATUSES = ("Pending", "Completed")

    def __init__(
        self,
        title,
        project_id,
        status="Pending",
        contributor_ids=None,
        id=None,
        created_at=None,
    ):
        super().__init__(id=id, created_at=created_at)
        self.title = title
        self.project_id = project_id
        self.status = status
        self.contributor_ids = list(contributor_ids) if contributor_ids else []

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Task title must be a non-empty string.")
        self._title = value.strip()

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}.")
        self._status = value

    def mark_complete(self):
        self.status = "Completed"

    def add_contributor(self, user_id):
        if user_id not in self.contributor_ids:
            self.contributor_ids.append(user_id)

    def to_dict(self):
        data = super().to_dict()
        data.update(
            {
                "title": self.title,
                "project_id": self.project_id,
                "status": self.status,
                "contributor_ids": self.contributor_ids,
            }
        )
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            title=data["title"],
            project_id=data["project_id"],
            status=data.get("status", "Pending"),
            contributor_ids=data.get("contributor_ids", []),
            created_at=data.get("created_at"),
        )
