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

## Monitoring

The app exposes metrics on `/metrics`. Prometheus scrapes it every 5 seconds (`prometheus/prometheus.yml`).

Metrics we use:

- `http_requests_total`: number of requests, by endpoint and status (`2xx`, `4xx`)
- `http_request_duration_seconds`: how long requests take
- `todos_total`: how many todos are stored right now

Grafana loads the data sources and the dashboard from files in `grafana/`, so there is nothing to set up by hand. The dashboard opens as the home page and has six panels:

- Requests per second
- Response time (95th percentile)
- Todos right now
- Errors (4xx) in the last 15 minutes
- App status (UP / DOWN)
- App logs from Loki

### Alerts

Two alert rules are in `prometheus/alerts.yml`. You can see them at http://localhost:9090/alerts.

| Alert | When it fires |
| --- | --- |
| `AppDown` | Prometheus cannot reach the app for 30 seconds |
| `TooManyErrors` | More than 0.5 client errors (4xx) per second for 1 minute |

### Generating traffic

The dashboard is empty until the app gets some requests. This script sends normal requests and some bad ones (empty titles, ids that do not exist):

```bash
./scripts/traffic.sh 100
```

The number is how many rounds to run. With enough rounds, `TooManyErrors` starts firing.

## Logs

The app writes one JSON line per log, with `time`, `level`, `message` and `student_id`:

```json
{"time": "2026-12-20T14:31:07+00:00", "level": "warning", "message": "tried to create a todo with an empty title", "student_id": "20222022607,20222022633"}
```

- `info`: a todo was listed, created, updated or deleted
- `warning`: someone tried to use an empty title
- `error`: a todo id was not found

Promtail reads the logs of containers that have the label `logging=promtail` and sends them to Loki. It also turns the `level` field into a label, so we can filter by it.

To search the logs, open Grafana, go to **Explore** and pick **Loki**. Some queries:

```
{container="todo-app"}                      all app logs
{container="todo-app", level="error"}       only errors
{container="todo-app"} |= "empty"           logs that contain "empty"
```
