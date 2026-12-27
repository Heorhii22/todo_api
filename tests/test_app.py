from typing import Any

import pytest

from flask.testing import FlaskClient


TEST_TODO = {"userId": 1, "title": "test text"}

def test_list_todos_is_empty_at_start(client: FlaskClient) -> None:
    response = client.get("/todos")
    assert response.status_code == 200
    assert response.get_json() == []

def test_create_todo_returns_created_todo(client: FlaskClient) -> None:
    response = client.post("/todos", json=TEST_TODO)

    assert response.status_code == 201
    assert response.headers["Location"] == "/todos/1"
    assert response.get_json() == {"id": 1, "userId": 1, "title": "test text", "completed": False}

def test_created_todo_is_saved(client: FlaskClient) -> None:
    # До создания тудушки список пустой
    before_creation = client.get("/todos")
    assert before_creation.get_json() == []

    # Создаём, добавляем тудушку
    response = client.post("/todos", json=TEST_TODO)
    assert response.status_code == 201

    # Проверяем что тудушка добавилась и список задач теперь не пустой
    after_creation = client.get("/todos")
    assert after_creation.get_json() == [{"id": 1, "userId": 1, "title": "test text", "completed": False}]


def test_get_todo_returns_todo(client: FlaskClient) -> None:
    response = client.post("/todos", json=TEST_TODO)
    assert response.status_code == 201

    response = client.get("/todos/1")
    assert response.status_code == 200
    assert response.get_json() == {"id": 1, "userId": 1, "title": "test text", "completed": False}


@pytest.mark.parametrize("data, message",
                         [
                             pytest.param({"userId": 1}, "title", id="no title"),
                             pytest.param({"title": "test"}, "userId", id="no userId"),
                             pytest.param({"userId": 1, "title": ""}, "title", id="empty title"),
                             pytest.param({"userId": "", "title": "test"}, "userId", id="empty userId"),
                             pytest.param({"userId": True, "title": "test title"}, "userId", id="bool in userId"),
                             pytest.param({"userId": 1, "title": "    "}, "title", id="only spaces title"),
                             pytest.param({"userId": 1, "title": "test", "completed": "yes"}, "completed", id="string completed field"),
                             pytest.param([1, 2], "JSON object", id="list-type data")
                         ])
def test_create_todo_with_invalid_data_returns_400(client: FlaskClient, 
                                                   data: Any, 
                                                   message: str) -> None:
    response = client.post("/todos", json=data)
    assert response.status_code == 400
    assert message in response.get_json()["error"]
    assert client.get("/todos").get_json() == []


def test_patch_change_correct_field(client: FlaskClient) -> None:
    client.post("/todos", json=TEST_TODO)
    expected = {"id": 1, "userId": 1, "title": "test text", "completed": True}
    
    response = client.patch("/todos/1", json={"completed": True})
    assert response.status_code == 200
    assert response.get_json() == expected
    assert client.get("/todos/1").get_json() == expected


@pytest.mark.parametrize("data, message", 
                         [
                             pytest.param({"userId": "abcde"}, "userId", id="change 'userId' field with incorrect type data"),
                             pytest.param({"title": 124394}, "title", id="change 'title' field with incorrect type data"),
                             pytest.param({"completed": "yes"}, "completed", id="change 'completed' field with incorrect type data"),
                             pytest.param(["completed", True], "JSON", id="change with invalid data type")
                         ])
def test_patch_with_invalid_data_returns_400(client: FlaskClient, 
                                             data: Any,
                                             message: str) -> None:
    client.post("/todos", json=TEST_TODO)
    expected = {"id": 1, "userId": 1, "title": "test text", "completed": False}

    response = client.patch("/todos/1", json=data)
    assert response.status_code == 400
    assert message in response.get_json()["error"]
    
    assert client.get("/todos/1").get_json() == expected
    

def test_delete_todo(client: FlaskClient) -> None:
    client.post("/todos", json=TEST_TODO)

    response = client.delete("/todos/1")
    assert response.status_code == 204
    assert response.data == b""
    assert client.get("/todos/1").status_code == 404
    assert client.get("/todos").get_json() == []


@pytest.mark.parametrize("method, data", 
                         [
                             pytest.param("GET", None, id="get"),
                             pytest.param("PATCH", {"completed": True}, id="patch"),
                             pytest.param("DELETE", None, id="delete")
                         ])
def test_request_non_existent_todo_returns_404(client: FlaskClient, method: str, data: Any) -> None:
    response = client.open("/todos/0", method=method, json=data)
    assert response.status_code == 404
    assert "Todo 0 not found" in response.get_json()["error"]


FILTER_TODOS = [
    {"userId": 1, "title": "first", "completed": True},    # id 1
    {"userId": 2, "title": "second", "completed": True},   # id 2
    {"userId": 2, "title": "third", "completed": False},   # id 3
]


@pytest.mark.parametrize(
    ("query", "expected_ids"),
    [
        pytest.param("?userId=2", [2, 3], id="by-user"),
        pytest.param("?completed=true", [1, 2], id="completed"),
        pytest.param("?completed=false", [3], id="not-completed"),
        pytest.param("?userId=2&completed=true", [2], id="user-and-completed"),
        pytest.param("?userId=99", [], id="no-matches"),
    ],
)
def test_filter_todos(client: FlaskClient, query: str, expected_ids: list[int]) -> None:
    for item in FILTER_TODOS:
        client.post("/todos", json=item)

    response = client.get(f"/todos{query}")

    assert response.status_code == 200
    assert [todo["id"] for todo in response.get_json()] == expected_ids


@pytest.mark.parametrize("query, message",
                         [
                             pytest.param("?userId=qwe", "userId", id="string type of userId filter"),
                             pytest.param("?completed=yes", "completed", id="string type of completed filter")
                         ])
def test_filter_todos_with_invalid_query_returns_400(client: FlaskClient, query: str, message: str) -> None:
    response = client.get(f"/todos{query}")
    assert response.status_code == 400
    assert message in response.get_json()["error"]


def test_create_todo_without_json_returns_415(client: FlaskClient) -> None:
    response = client.post("/todos", data="text")
    assert response.status_code == 415
    assert response.get_json()["error"]