from fastapi import FastAPI, HTTPException
from prometheus_client import Gauge
from prometheus_fastapi_instrumentator import Instrumentator
from pydantic import BaseModel

from app.logs import get_logger

app = FastAPI(title="Todo API")
log = get_logger()

# Adds request count and response time metrics and serves them on /metrics.
Instrumentator().instrument(app).expose(app)

todos_total = Gauge("todos_total", "Number of todos stored right now")

# Todos are kept in memory, so they are lost when the app restarts.
todos = {}
next_id = 1


class TodoIn(BaseModel):
    title: str


class TodoUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None


def get_todo_or_404(todo_id: int):
    todo = todos.get(todo_id)
    if todo is None:
        log.error(f"todo {todo_id} not found")
        raise HTTPException(status_code=404, detail="todo not found")
    return todo


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/todos")
def list_todos():
    log.info(f"listed {len(todos)} todos")
    return list(todos.values())


@app.post("/todos", status_code=201)
def create_todo(item: TodoIn):
    global next_id
    title = item.title.strip()
    if not title:
        log.warning("tried to create a todo with an empty title")
        raise HTTPException(status_code=400, detail="title cannot be empty")

    todo = {"id": next_id, "title": title, "done": False}
    todos[next_id] = todo
    next_id += 1
    todos_total.set(len(todos))
    log.info(f"created todo {todo['id']}")
    return todo


@app.patch("/todos/{todo_id}")
def update_todo(todo_id: int, changes: TodoUpdate):
    todo = get_todo_or_404(todo_id)

    if changes.title is not None:
        title = changes.title.strip()
        if not title:
            log.warning(f"tried to set an empty title on todo {todo_id}")
            raise HTTPException(status_code=400, detail="title cannot be empty")
        todo["title"] = title
    if changes.done is not None:
        todo["done"] = changes.done

    log.info(f"updated todo {todo_id}")
    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    get_todo_or_404(todo_id)
    del todos[todo_id]
    todos_total.set(len(todos))
    log.info(f"deleted todo {todo_id}")
