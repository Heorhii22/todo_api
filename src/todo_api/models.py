from dataclasses import dataclass
from typing import Any


@dataclass
class Todo:
    id: int
    user_id: int
    title: str
    completed: bool


    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "userId": self.user_id, 
                "title": self.title, "completed": self.completed}