from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Todo API")

# Todos are kept in memory, so they are lost when the app restarts.
todos = {}
next_id = 1


class TodoIn(BaseModel):
    title: str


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
