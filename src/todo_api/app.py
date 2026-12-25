from flask import Flask, request
from typing import Any

from todo_api.errors import InvalidDataError, NotFoundError
from todo_api.models import validate_todo_data
from todo_api.storage import TodoStorage


def create_app() -> Flask:
    app = Flask(__name__)
    storage = TodoStorage()


    @app.errorhandler(NotFoundError)
    def handle_not_found(error: NotFoundError) -> tuple[dict[str, Any], int]:
        return {"error": str(error)}, 404


    @app.errorhandler(InvalidDataError)
    def handle_invalid_data(error: InvalidDataError) -> tuple[dict[str, Any], int]:
        return {"error": str(error)}, 400


    @app.get("/todos")
    def list_todos() -> list[dict[str, Any]]:
        return [todo.to_dict() for todo in storage.get_all_todos()]


    @app.get("/todos/<int:todo_id>")
    def get_todo(todo_id: int) -> dict[str, Any]:
        return storage.get_todo(todo_id).to_dict()
        

    @app.post("/todos")
    def create_todo() -> tuple[dict[str, Any], int] | tuple[dict[str, Any], int, dict[str, str]]:
        data = request.get_json()
        validate_todo_data(data)
        todo = storage.add_todo(data["userId"], data["title"], data.get("completed", False))
        return todo.to_dict(), 201, {"Location": f"/todos/{todo.id}"}

    return app