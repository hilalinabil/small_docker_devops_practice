# Task Manager API

Minimal FastAPI service built to practice Docker, Docker Compose, and CI/CD.
Storage is in-memory, so state resets whenever the process restarts.

## Requirements

- Python 3.11+
- `pip install -r requirements.txt`

## Run locally

Run every command from the repository root (the folder that contains `app/`),
not from inside `app/`.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port "${APP_PORT:-8000}"
```

Interactive docs: http://localhost:8000/docs

## Tests

```bash
pytest
```

## Configuration

Settings come from environment variables (or a local `.env`), parsed with
`pydantic-settings`. Real environment variables win over `.env` values.

| Variable    | Default            | Purpose                         |
| ----------- | ------------------ | ------------------------------- |
| `APP_NAME`  | `Task Manager API` | OpenAPI title                   |
| `APP_ENV`   | `development`      | Environment name                |
| `APP_PORT`  | `8000`             | Port used when starting uvicorn |
| `LOG_LEVEL` | `info`             | Uvicorn log level               |

## Endpoints

| Method   | Path                     | Description                              |
| -------- | ------------------------ | ---------------------------------------- |
| `GET`    | `/health`                | Liveness probe for HEALTHCHECK / CI      |
| `POST`   | `/tasks`                 | Create a task (starts as `PENDING`)      |
| `GET`    | `/tasks?status=PENDING`  | List tasks, optional status filter       |
| `GET`    | `/tasks/{id}`            | Get one task                             |
| `PATCH`  | `/tasks/{id}`            | Update title, description, and/or status |
| `POST`   | `/tasks/{id}/complete`   | Mark a task as `COMPLETED`               |
| `DELETE` | `/tasks/{id}`            | Delete a task                            |

Statuses follow a forward-only workflow: `PENDING -> IN_PROGRESS -> COMPLETED`.
Skipping ahead (`PENDING -> COMPLETED`) is allowed; moving backwards returns
`409 Conflict`. Re-completing a completed task is idempotent.

## Example

```bash
curl -X POST localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Write Dockerfile", "description": "Multi-stage build"}'

curl "localhost:8000/tasks?status=PENDING"
curl -X POST localhost:8000/tasks/<id>/complete

curl -X GET localhost:8000/tasks | jq # to list all the available tasks
 ```

## Layout

```text
app/
├── main.py            # app factory, router registration, error mapping
├── config.py          # pydantic-settings configuration
├── dependencies.py    # DI wiring (repository -> service)
├── models/task.py     # domain entity + TaskStatus enum
├── schemas/task.py    # TaskCreate / TaskUpdate / TaskResponse DTOs
├── repositories/      # in-memory storage (dict + lock)
├── services/          # business logic + status transitions
└── routers/           # HTTP controllers (/health, /tasks)
tests/                 # pytest unit + integration tests
```
