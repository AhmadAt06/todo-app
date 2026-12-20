import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


@pytest.fixture(autouse=True)
def clean_todos():
    # Start every test with an empty list.
    main.todos.clear()
    main.next_id = 1


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_list_todos():
    response = client.post("/todos", json={"title": "buy milk"})
    assert response.status_code == 201
    assert response.json() == {"id": 1, "title": "buy milk", "done": False}

    response = client.get("/todos")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_create_todo_with_empty_title():
    response = client.post("/todos", json={"title": "   "})
    assert response.status_code == 400


def test_update_todo():
    client.post("/todos", json={"title": "buy milk"})

    response = client.patch("/todos/1", json={"done": True})
    assert response.status_code == 200
    assert response.json()["done"] is True


def test_update_missing_todo():
    response = client.patch("/todos/99", json={"done": True})
    assert response.status_code == 404


def test_delete_todo():
    client.post("/todos", json={"title": "buy milk"})

    response = client.delete("/todos/1")
    assert response.status_code == 204
    assert client.get("/todos").json() == []

    response = client.delete("/todos/1")
    assert response.status_code == 404


def test_metrics_endpoint():
    client.post("/todos", json={"title": "buy milk"})

    response = client.get("/metrics")
    assert response.status_code == 200
    assert "todos_total 1.0" in response.text
