# mdg-control-tower

Portfolio-ready Supply Chain Master Data Governance Control Tower.

This project validates synthetic ERP-style supply chain master data, turns data-quality failures into steward-owned exceptions, and provides the backend foundation for simulating how bad master data affects planning, inventory, and service.

All data in this repository is synthetic and generated for demonstration purposes.

## Phase 1 Scope

Implemented:

- FastAPI backend foundation
- SQLAlchemy domain models
- SQLite local MVP database with `DATABASE_URL` override for PostgreSQL
- Synthetic clean and dirty seed data
- Python validation rule engine
- Validation exceptions with severity, owner, workflow status, business impact, and timestamps
- API endpoints for seeding, validation, rule catalog, domains, KPIs, and exception workflow updates
- pytest coverage for seed generation, validation rules, workflow status updates, and API smoke behavior

Not yet implemented:

- React/Vite frontend
- Impact simulator package behavior
- Golden master export UI
- Docker Compose
- Screenshots

## Business Problem

Supply chain planning systems depend on master data such as lead times, approved suppliers, MOQ, lot size, safety stock, plants, and BOMs. When that data is incomplete, duplicated, stale, or inconsistent, planning teams can see distorted supply plans, service risk, excess inventory, poor supplier execution, and avoidable manual firefighting.

This app demonstrates how analytics teams can operationalize master data governance for ERP and planning environments by converting rule failures into a visible exception backlog and steward workflow.

## Architecture

```text
apps/
  api/                 FastAPI backend
packages/
  rule_engine/         Validation rules and exception builder
  impact_simulator/    Placeholder package for a later phase
data/
  seeds/               Synthetic ERP-style data generator
tests/                 pytest suite
docs/                  API and demo documentation
```

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run Locally

```powershell
uvicorn apps.api.app.main:app --reload
```

API docs:

- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Seed The Database

Dirty demo data:

```powershell
python -m apps.api.app.seed --dirty --reset
```

Clean data:

```powershell
python -m apps.api.app.seed --clean --reset
```

## Run Validation

```powershell
curl -X POST http://127.0.0.1:8000/validation/run
```

Then inspect:

```powershell
curl http://127.0.0.1:8000/exceptions
curl http://127.0.0.1:8000/kpis/data-quality-health
```

## Test

```powershell
pytest
```

## Demo Flow

1. Seed dirty synthetic ERP-style records.
2. Run validation.
3. Review health KPIs and exception backlog.
4. Assign an exception and move it through `open`, `assigned`, `in_review`, `approved`, `rejected`, or `resolved`.
5. Explain how bad lead times, MOQ, lot size, source list, and BOM data affect planning reliability.

## KPIs

- Total exceptions
- Open exceptions
- Critical exceptions
- Exceptions by severity
- Exceptions by domain
- Rule catalog count

## API Endpoint List

See [docs/api.md](docs/api.md).

## Screenshots

Placeholders for later phases:

- Executive data-quality health page
- Exception backlog page
- Rule catalog page
- Impact simulator page
- Golden master export page

## Limitations

- Local MVP defaults to SQLite.
- PostgreSQL is supported through `DATABASE_URL` but no Docker Compose is included in Phase 1.
- Validation rules are intentionally transparent Python functions, not a full rules DSL.
- Seed data is synthetic and should not be represented as real company data.

