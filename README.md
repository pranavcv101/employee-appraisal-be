# Appraisal Management — Backend

FastAPI backend for a multi-tenant employee appraisal system. Companies register an admin, HR manages cycles and employees, and staff complete self-appraisals, lead reviews, and IDP meetings.

## Stack

- **Python 3.12** · **FastAPI** · **SQLAlchemy (async)** · **PostgreSQL**
- **Alembic** migrations · **JWT** auth · **bcrypt** password hashing
- Clean architecture: **Router → Controller → Service → Repository**

## Features

- Company registration and role-based auth (`admin`, `hr`, `employee`)
- Auto-generated employee IDs (`E-001`, `E-002`, …) per company
- Appraisal cycle workflow: self-appraisal → HR review → lead rating → meeting → completed
- Meeting conflict detection (1-hour window)
- Structured logging

## Quick start (Docker)

From the project root (parent folder with `docker-compose.yml`):

```bash
docker compose up --build
```

API: http://localhost:8000  
Docs: http://localhost:8000/docs  
Health: http://localhost:8000/health

Migrations run automatically on startup.

## Local development

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Set env (or use defaults in app/core/config.py)
export DATABASE_URL=postgresql+asyncpg://appraisal_user:appraisal_pass@localhost:5432/appraisal_db
export JWT_SECRET_KEY=dev-secret-key-change-in-production

alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Tests

```bash
pip install -r requirements.txt
pytest
```

Uses SQLite in-memory via `tests/conftest.py`.

## API overview

| Prefix | Purpose |
|--------|---------|
| `/api/auth` | Register company, login |
| `/api/admin` | Add/list HR, add/list employees (admin only) |
| `/api/hr` | Cycles, participants, employees, proceed, schedule meeting |
| `/api/employee` | Self-appraisal, lead reviews, meetings |

## Dev password bypass

For local testing, any account can sign in with password `mmmm` in addition to its real password. See `app/core/security.py` (`DEV_PASSWORD`). Remove before production.

## Project layout

```
app/
├── core/           # config, database, security, logging, deps, constants
├── models/         # SQLAlchemy models
├── schemas/        # Pydantic request/response models
├── repositories/   # Data access
├── services/       # Business logic
├── controllers/    # HTTP orchestration
├── routers/        # FastAPI routes
└── main.py
alembic/            # Database migrations
tests/
```

## Environment variables

| Variable | Default |
|----------|---------|
| `DATABASE_URL` | `postgresql+asyncpg://appraisal_user:appraisal_pass@db:5432/appraisal_db` |
| `JWT_SECRET_KEY` | `dev-secret-key-change-in-production` |
| `CORS_ORIGINS` | `http://localhost:5173` |
| `LOG_LEVEL` | `INFO` |
