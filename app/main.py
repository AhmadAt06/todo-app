from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Todo API")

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
        raise HTTPException(status_code=404, detail="todo not found")
    return todo


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/todos")
def list_todos():
    return list(todos.values())


@app.post("/todos", status_code=201)
def create_todo(item: TodoIn):
    global next_id
    title = item.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="title cannot be empty")

    todo = {"id": next_id, "title": title, "done": False}
    todos[next_id] = todo
    next_id += 1
    return todo


@app.patch("/todos/{todo_id}")
def update_todo(todo_id: int, changes: TodoUpdate):
    todo = get_todo_or_404(todo_id)

    if changes.title is not None:
        title = changes.title.strip()
        if not title:
            raise HTTPException(status_code=400, detail="title cannot be empty")
        todo["title"] = title
    if changes.done is not None:
        todo["done"] = changes.done

    return todo


@app.delete("/todos/{todo_id}", status_code=204)
def delete_todo(todo_id: int):
    get_todo_or_404(todo_id)
    del todos[todo_id]
