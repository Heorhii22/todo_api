from todo_api.models import Todo
from todo_api.errors import NotFoundError

class TodoStorage:
    def __init__(self) -> None:
        self._todos: dict[int, Todo] = {}
        self._next_id = 1


    def get_all_todos(self) -> list[Todo]:
        return list(self._todos.values())


    def get_todo(self, todo_id: int) -> Todo:
        if todo_id not in self._todos:
            raise NotFoundError(f"Todo {todo_id} not found")

        return self._todos[todo_id]


    def add_todo(self, user_id: int, todo_title: str, completed: bool = False) -> Todo:
        todo = Todo(id=self._next_id, user_id=user_id, title=todo_title, completed=completed)
        self._todos[todo.id] = todo
        self._next_id += 1

        return todo


    def change_todo(self, todo_id: int, updated_user_id: int, updated_title: str, updated_completed: bool) -> Todo:
        todo = self.get_todo(todo_id)
        todo.user_id = updated_user_id
        todo.title = updated_title
        todo.completed = updated_completed

        return todo


    def delete_todo(self, todo_id: int) -> None:
        self.get_todo(todo_id)
        del self._todos[todo_id]
