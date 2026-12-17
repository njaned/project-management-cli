from datetime import datetime


class BaseModel:
    def __init__(self, id=None, created_at=None):
        self.id = id
        self.created_at = created_at or datetime.now().isoformat()

    def to_dict(self):
        return {
            "id": self.id,
            "created_at": self.created_at,
        }
