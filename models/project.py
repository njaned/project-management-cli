from dateutil import parser as date_parser

from models.base import BaseModel


class Project(BaseModel):
    def __init__(
        self,
        title,
        user_id,
        description="",
        due_date=None,
        contributor_ids=None,
        id=None,
        created_at=None,
    ):
        super().__init__(id=id, created_at=created_at)
        self.title = title
        self.user_id = user_id
        self.description = description
        self.due_date = due_date
        self.contributor_ids = list(contributor_ids) if contributor_ids else []

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Project title must be a non-empty string.")
        self._title = value.strip()

    @property
    def due_date(self):
        return self._due_date

    @due_date.setter
    def due_date(self, value):
        if value is None or str(value).strip() == "":
            self._due_date = None
            return
        try:
            parsed = date_parser.parse(str(value))
            self._due_date = parsed.strftime("%Y-%m-%d")
        except (ValueError, TypeError):
            raise ValueError(f"Invalid due date: '{value}'. Use YYYY-MM-DD format.")

    def add_contributor(self, user_id):
        if user_id not in self.contributor_ids:
            self.contributor_ids.append(user_id)

    def to_dict(self):
        data = super().to_dict()
        data.update(
            {
                "title": self.title,
                "user_id": self.user_id,
                "description": self.description,
                "due_date": self.due_date,
                "contributor_ids": self.contributor_ids,
            }
        )
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            title=data["title"],
            user_id=data["user_id"],
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            contributor_ids=data.get("contributor_ids", []),
            created_at=data.get("created_at"),
        )
