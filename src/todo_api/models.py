from dataclasses import dataclass
from typing import Any

from todo_api.errors import InvalidDataError


@dataclass
class Todo:
    id: int
    user_id: int
    title: str
    completed: bool


    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "userId": self.user_id, "title": self.title, "completed": self.completed}


def validate_todo_data(data: Any) -> None:
        if not isinstance(data, dict):
            raise InvalidDataError("Data must be a JSON object")

        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            raise InvalidDataError("Missing 'title' value, must be non empty string")

        user_id = data.get("userId")    
        if not isinstance(user_id, int) or isinstance(user_id, bool):
            raise InvalidDataError("Missing 'userId' value, must be an integer")

        completed = data.get("completed", False)
        if not isinstance(completed, bool):
             raise InvalidDataError("Todo completed status must be bool")