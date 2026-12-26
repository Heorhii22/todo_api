from flask import Flask, request
from werkzeug.exceptions import HTTPException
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


    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException) -> tuple[dict[str, Any], int]:
        return {"error": error.description}, error.code or 500


    @app.get("/todos")
    def list_todos() -> list[dict[str, Any]]:
        todos = storage.get_all_todos()
        
        # Фильтруем по userId наш список обьектов тудушек
        user_id = request.args.get("userId")
        if user_id is not None:
            try:
                user_id_num = int(user_id)  
            except ValueError as error:
                raise InvalidDataError("Parameter 'userId' must be number") from error

            todos = [todo for todo in todos if todo.user_id == user_id_num]

        completed = request.args.get("completed")
        if completed is not None:
            if completed == "true":
                is_completed = True

            elif completed == "false":
                is_completed = False

            else:
                raise InvalidDataError("Parameter 'completed' must be 'true' or 'false'")

            todos = [todo for todo in todos if todo.completed == is_completed]
        
        return [todo.to_dict() for todo in todos]
                

    @app.get("/todos/<int:todo_id>")
    def get_todo(todo_id: int) -> dict[str, Any]:
        return storage.get_todo(todo_id).to_dict()
        

    @app.post("/todos")
    def create_todo() -> tuple[dict[str, Any], int, dict[str, str]]:
        data = request.get_json()
        validate_todo_data(data)
        todo = storage.add_todo(data["userId"], data["title"], data.get("completed", False))
        return todo.to_dict(), 201, {"Location": f"/todos/{todo.id}"}

    
    @app.patch("/todos/<int:todo_id>")
    def update_todo(todo_id: int) -> dict[str, Any]:
        changes = request.get_json()
        if not isinstance(changes, dict):
            raise InvalidDataError("Data must be a JSON object")

        data = storage.get_todo(todo_id).to_dict()
        data.update(changes)
        validate_todo_data(data)
        updated_todo = storage.change_todo(todo_id, data["userId"], data["title"], data["completed"])

        return updated_todo.to_dict()
    
    
    @app.delete("/todos/<int:todo_id>")
    def delete_todo(todo_id: int) -> tuple[str, int]:
        storage.delete_todo(todo_id)
        return "", 204
    
    return app



