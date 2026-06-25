# Architecture

mdg-control-tower is a local full-stack portfolio MVP. It uses FastAPI for backend APIs, SQLAlchemy for persistence, Python packages for validation and impact logic, and React/Vite for the control tower UI. SQLite works out of the box; PostgreSQL requires a separate SQLAlchemy driver such as `psycopg`.

```mermaid
flowchart LR
    Seed[Synthetic seed generator] --> DB[(SQLite local database)]
    API[FastAPI backend] --> DB
    Rules[Python rule engine] --> API
    Impact[Impact simulator] --> API
    API --> Web[React/Vite control tower]
    Web --> Pages[Overview, Domain Health, Backlog, Rules, Impact, Exports]
    API --> CSV[Golden master CSV exports]
```

## Backend

- `apps/api/app/main.py`: FastAPI app and endpoints.
- `apps/api/app/models.py`: SQLAlchemy models.
- `apps/api/app/schemas.py`: Pydantic response and request schemas.
- `apps/api/app/seed.py`: command-line seed entry point.
- `apps/api/app/database.py`: engine/session setup and database initialization.

## Domain Packages

- `packages/rule_engine/rules.py`: rule catalog metadata.
- `packages/rule_engine/engine.py`: validation execution and exception construction.
- `packages/impact_simulator/simulator.py`: directional planning-impact estimates.

## Frontend

- `apps/web/src/App.tsx`: app shell and pages.
- `apps/web/src/api.ts`: FastAPI client layer.
- `apps/web/src/metrics.ts`: frontend KPI and domain health calculations.
- `apps/web/src/styles.css`: dashboard styling.

## Data Flow

1. Seed generator creates synthetic clean or dirty ERP-style records.
2. Records are stored in SQLite through SQLAlchemy models.
3. Validation endpoint runs the Python rule engine.
4. Rule failures are stored as validation exceptions.
5. Frontend loads KPIs, exceptions, rules, master data, and impact summary from FastAPI.
6. Users move exceptions through workflow statuses.
7. Golden master exports provide simple CSV extracts after filtering high-impact unresolved exception keys.

## Deployment Boundary

This repository is a local MVP. It is not packaged as a production deployment yet. Recommended next steps are Docker Compose, Alembic migrations, CI, and production authentication.
