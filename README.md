# mdg-control-tower

Portfolio-ready Supply Chain Master Data Governance Control Tower.

This project validates synthetic ERP-style supply chain master data, turns data-quality failures into steward-owned exceptions, and shows how bad master data can distort planning, inventory, and service.

All data in this repository is synthetic and generated for demonstration purposes.

## Current Scope

Implemented:

- FastAPI backend foundation
- SQLAlchemy domain models
- SQLite local MVP database with `DATABASE_URL` override for PostgreSQL
- Synthetic clean and dirty seed data
- Python validation rule engine
- Validation exceptions with severity, owner, workflow status, business impact, and timestamps
- API endpoints for seeding, validation, rule catalog, domains, KPIs, and exception workflow updates
- React/Vite/TypeScript control tower frontend
- Executive overview, domain health, exception backlog, rule catalog, impact simulator, and golden master export pages
- Minimal backend impact simulator endpoint
- Minimal CSV export endpoints for cleaned master-data extracts
- pytest coverage for seed generation, validation rules, workflow status updates, and API smoke behavior

Not yet implemented:

- Docker Compose
- Real ERP connectors or production identity/access control

## Business Problem

Supply chain planning systems depend on master data such as lead times, approved suppliers, MOQ, lot size, safety stock, plants, and BOMs. When that data is incomplete, duplicated, stale, or inconsistent, planning teams can see distorted supply plans, service risk, excess inventory, poor supplier execution, and avoidable manual firefighting.

This app demonstrates how analytics teams can operationalize master data governance for ERP and planning environments by converting rule failures into a visible exception backlog and steward workflow.

## Architecture

```text
apps/
  api/                 FastAPI backend
  web/                 React/Vite frontend
packages/
  rule_engine/         Validation rules and exception builder
  impact_simulator/    Directional planning impact estimator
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

Backend:

```powershell
.\.venv\Scripts\python -m uvicorn apps.api.app.main:app --reload
```

API docs:

- Swagger UI: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Frontend:

```powershell
cd apps\web
npm install
npm run dev
```

Web app:

- Vite dev server: http://127.0.0.1:5173
- Optional API override: set `VITE_API_BASE_URL` before running `npm run dev`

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
.\.venv\Scripts\python -m pytest
cd apps\web
npm run build
```

## Demo Flow

1. Start the FastAPI backend and React frontend.
2. In the frontend, confirm `Backend online`.
3. Click `Seed dirty data + validate` to load synthetic ERP-style master data and create visible exceptions.
4. Use Executive Overview to discuss why master data quality matters for MRP, inventory buffers, sourcing, and service levels.
5. Use Domain Health to show which domains are creating the largest operational risk.
6. Use Exception Backlog to move a failure through `open`, `assigned`, `in_review`, `approved`, `rejected`, or `resolved`.
7. Use Rule Catalog to explain transparent governance logic, not black-box scoring.
8. Use Impact Simulator to show directional inventory distortion, service-risk exposure, and planning volatility.
9. Use Golden Master Export to download cleaned CSV extracts for materials, suppliers, BOMs, and source lists.

Interview framing:

- Supply chain operations: bad master data causes late purchase orders, excess stock, shortages, and planner firefighting.
- ERP and planning systems: lead time, MOQ, source list, safety stock, and BOM quality directly shape MRP outputs.
- Analytics leadership: the control tower translates raw data defects into prioritized exceptions, owners, workflow states, and business impact.
- Six-figure analytics roles: this demonstrates full-stack analytics product thinking across data modeling, rules, API design, frontend UX, testing, and executive storytelling.

## KPIs

- Total exceptions
- Open exceptions
- Critical exceptions
- Exceptions by severity
- Exceptions by domain
- Rule catalog count
- Overall data-quality score
- Duplicate rate
- Referential-integrity failures
- Inventory distortion estimate
- Service-risk exposure estimate
- Exception SLA aging

## API Endpoint List

See [docs/api.md](docs/api.md).

## Screenshots

See [docs/screenshots/README.md](docs/screenshots/README.md).

Expected placeholders:

- Executive Overview
- Domain Health
- Exception Backlog
- Rule Catalog
- Impact Simulator
- Golden Master Export

## Limitations

- Local MVP defaults to SQLite.
- PostgreSQL is supported through `DATABASE_URL` but no Docker Compose is included yet.
- Validation rules are intentionally transparent Python functions, not a full rules DSL.
- Impact simulation is directional and synthetic, not a financial forecast.
- Seed data is synthetic and should not be represented as real company data.
