from models.base import BaseModel


class User(BaseModel):
    def __init__(self, name, email="", id=None, created_at=None):
        super().__init__(id=id, created_at=created_at)
        self.name = name
        self.email = email

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("User name must be a non-empty string.")
        self._name = value.strip()

    def to_dict(self):
        data = super().to_dict()
        data.update(
            {
                "name": self.name,
                "email": self.email,
            }
        )
        return data

    @classmethod
    def from_dict(cls, data):
        return cls(
            id=data.get("id"),
            name=data["name"],
            email=data.get("email", ""),
            created_at=data.get("created_at"),
        )
