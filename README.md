# MiniTaskManager

MiniTaskManager is a REST API for managing tasks. You can create, list, edit, and delete tasks, or toggle their completion status. The API uses FastAPI, PostgreSQL, and asynchronous SQLAlchemy with asyncpg. Redis caches task reads for up to 60 seconds.

## Run with Docker Compose

Install Docker and Docker Compose, then copy the environment template from the project root.

```bash
cp .env.example .env
```

Set `POSTGRES_USER`, `POSTGRES_PASSWORD`, and `POSTGRES_DB` in `.env`. Use the same values in `DATABASE_URL` and set the database hostname to `db`, the name of the Compose service.

```dotenv
POSTGRES_USER=task_user
POSTGRES_PASSWORD=local_dev_password
POSTGRES_DB=tasks
DATABASE_URL=postgresql+asyncpg://task_user:local_dev_password@db:5432/tasks
REDIS_URL=redis://redis:6379/0
```

```bash
docker compose up --build -d
```

The application creates the tasks table at startup. Open [Swagger UI](http://localhost:8000/docs) to try the API.

## Run locally without Docker

Install Python 3.14 and start a PostgreSQL server with an existing database. Copy `.env.example` to `.env` and set `DATABASE_URL` to point to your database. If PostgreSQL runs on the same machine, use `localhost` and the port your server listens on. Set `REDIS_URL=redis://localhost:6379/0` for a local Redis instance. The API falls back to PostgreSQL when Redis is unavailable.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

## API endpoints

| Method | Path | Action |
| --- | --- | --- |
| GET | `/api/v1/tasks` | List tasks |
| POST | `/api/v1/tasks` | Create a task |
| GET | `/api/v1/tasks/{task_id}` | Get a task by ID |
| PATCH | `/api/v1/tasks/{task_id}` | Update a task |
| PATCH | `/api/v1/tasks/{task_id}/toggle` | Toggle task completion |
| DELETE | `/api/v1/tasks/{task_id}` | Delete a task |

To create a task, send `title` and `text`. A title must be 1–100 characters long and contain at least one non-whitespace character. The optional `is_done` field defaults to `false`.

```bash
curl -X POST http://localhost:8000/api/v1/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title":"Try the API","text":"Create your first task"}'
```
