# Todo App

A small to-do API we built for the ESOF401 Software Deployment & Maintenance final project at Istanbul Nişantaşı University.

The app itself is simple on purpose. The project is about packaging it with Docker, building it with GitHub Actions, and watching it with Prometheus, Grafana and Loki.

| Name | Student ID | GitHub |
| --- | --- | --- |
| Ahmad Ataya | 20222022607 | [AhmadAt06](https://github.com/AhmadAt06) |
| Elıs Azmioğlu | 20222022633 | [elisazmioglu](https://github.com/elisazmioglu) |

## How to run

You need Docker. This starts the app together with Prometheus, Grafana, Loki and Promtail:

```bash
docker compose up -d --build
```

Then open:

- App: http://localhost:8000
- API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin / admin, only for local testing)

To stop everything:

```bash
docker compose down
```

### Without Docker

You need Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Endpoints

| Method | Path | What it does |
| --- | --- | --- |
| GET | `/health` | Returns `{"status": "ok"}` if the app is running |
| GET | `/todos` | Lists all todos |
| POST | `/todos` | Creates a todo, body: `{"title": "buy milk"}` |
| PATCH | `/todos/{id}` | Changes the title or marks it done, body: `{"done": true}` |
| DELETE | `/todos/{id}` | Deletes a todo |
| GET | `/metrics` | Metrics for Prometheus |

An empty title returns `400`, and an id that does not exist returns `404`.

Todos are kept in memory, so they are gone when the app restarts.

Quick try:

```bash
curl -X POST localhost:8000/todos -H "Content-Type: application/json" -d '{"title": "buy milk"}'
curl localhost:8000/todos
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

The tests check the health endpoint, creating, updating and deleting todos, the 400 and 404 errors, and that `/metrics` shows the todo count.

## Docker

The `Dockerfile` uses `python:3.12-slim`. It installs the dependencies before copying the code, so rebuilding after a code change is fast. The app runs as a normal user, not root.

To build and run only the app:

```bash
docker build -t todo-app .
docker run -p 8000:8000 todo-app
```

## CI

`.github/workflows/ci.yml` runs on every push and pull request to `main`:

1. **test**: installs the dependencies and runs `pytest`.
2. **build**: runs only if the tests pass. It builds the Docker image and, on a push to `main`, pushes it to GitHub Container Registry.

The image is tagged with `latest` and the commit hash:

```bash
docker pull ghcr.io/ahmadat06/todo-app:latest
```

Logging in to the registry uses the `GITHUB_TOKEN` that GitHub gives the workflow, so there are no passwords in the repo.
