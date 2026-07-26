# mdg-control-tower

Supply Chain Master Data Governance Control Tower: a portfolio-ready analytics product that validates ERP-style master data, routes data-quality exceptions through steward workflows, and shows how bad master data can distort planning, inventory, and service.

All records in this repository are synthetic and generated for demonstration purposes.

## Business Problem

Supply chain planning depends on master data that is often treated as static background information: material masters, supplier masters, plant/site records, source lists, lead times, MOQs, lot sizes, safety stock, planner ownership, and BOMs. In an ERP or planning environment, bad values in those tables become bad planning signals.

Typical failure modes:

- Duplicate material or supplier records split demand, inventory, spend, and performance history.
- Missing approved suppliers create sourcing escalations and manual planner work.
- Bad lead times distort need dates, expedite signals, and service-risk calculations.
- Invalid MOQ or lot-size values inflate inventory or generate infeasible purchase proposals.
- Broken BOM or source-list references cause material requirements planning to miss required components or supply options.
- Stale records drift away from real supplier, plant, and planning conditions.

This project turns those data defects into visible exceptions with severity, owner, workflow state, and business impact.

## Why This Matters

For supply chain operations, master data quality is not a back-office hygiene metric. It directly affects:

- Inventory: excess stock, incorrect buffers, and working-capital load.
- Service: stockout exposure, late purchase orders, and customer-order risk.
- Planning reliability: unstable MRP outputs, noisy exception messages, and manual firefighting.
- Governance: unclear ownership, weak auditability, and recurring data-quality defects.
- Analytics credibility: dashboards and forecasts that inherit broken source data.

The control tower story is simple: bad ERP master data creates bad planning; governed data creates better planning decisions.

## Key Features

- Synthetic clean and dirty ERP-style seed data.
- SQLAlchemy domain models for materials, suppliers, plants, supplier-material source lists, BOMs, and validation exceptions.
- Python validation rule engine with transparent rule metadata.
- FastAPI endpoints for seed, validation, KPIs, master data, rule catalog, exception workflow, impact summary, and CSV exports.
- React/Vite/TypeScript frontend with six demo-ready pages:
  - Executive Overview
  - Domain Health
  - Exception Backlog
  - Rule Catalog
  - Impact Simulator
  - Golden Master Export
- Steward workflow states: `open`, `assigned`, `in_review`, `approved`, `rejected`, `resolved`.
- Directional impact simulator for inventory distortion, service-risk exposure, and planning volatility.
- Golden master CSV exports for cleaned materials, suppliers, BOMs, and source lists.
- Backend tests and frontend production build checks.

## Architecture Overview

```text
apps/
  api/                  FastAPI backend and SQLAlchemy persistence
  web/                  React/Vite/TypeScript frontend
packages/
  rule_engine/          Validation rules and exception builder
  impact_simulator/     Directional planning impact estimator
data/
  seeds/                Synthetic ERP-style data generation
tests/                  pytest suite
docs/                   API, methodology, demo, architecture, screenshots
```

Local MVP storage defaults to SQLite at `mdg_control_tower.db`. PostgreSQL can be introduced with `DATABASE_URL` without changing the domain model layer, but a PostgreSQL SQLAlchemy driver such as `psycopg` must be installed separately.

More detail: [docs/architecture.md](docs/architecture.md)

## Data Model Summary

| Domain | Purpose | Example fields |
| --- | --- | --- |
| Materials | Planning and inventory master data | material number, type, UOM, planner owner, safety stock, standard cost |
| Suppliers | Supplier master records | supplier number, country, status, quality rating |
| Plants | Site/location master data | plant code, region, timezone, status |
| Supplier-material source lists | Approved sourcing and planning parameters | material, supplier, plant, approved source, lead time, MOQ, lot size |
| BOMs | Parent/component planning structure | parent material, component material, plant, quantity per, scrap percent |
| Validation exceptions | Data-quality workflow backlog | severity, domain, field, rule, impact, owner, status, timestamps |

## Rule Catalog Summary

The rule engine is intentionally transparent Python, not a black-box scoring system. Rule categories include:

- Completeness: required material, supplier, and plant fields.
- Duplicates: repeated material numbers and supplier numbers.
- Referential integrity: missing material, supplier, plant, and BOM references.
- Planning parameters: invalid lead times, MOQ, lot size, and safety stock.
- Approved sourcing: active externally sourced materials without approved supply.
- Staleness: records not reviewed within the configured window.
- BOM consistency: recursive BOM rows, invalid quantity, and invalid scrap percent.

See `packages/rule_engine/rules.py` for the rule catalog and business-impact text.

## KPI Definitions

| KPI | Definition |
| --- | --- |
| Overall data-quality score | Frontend score from critical, high, and medium exception load. Higher is better. |
| Open exceptions | Validation exceptions not yet marked `resolved`. |
| High-severity exceptions | Count of `critical` and `high` exceptions. |
| Duplicate rate | Duplicate material and supplier failures divided by material plus supplier record count. |
| Referential-integrity failures | Rule failures where record links are broken, such as source-list or BOM references. |
| Simulated inventory distortion | Directional estimate from MOQ, safety stock, and lead-time failures. |
| Simulated service-risk exposure | Directional estimate from approved-source, lead-time, and referential-integrity failures. |
| Exception SLA aging | Open exceptions older than seven days. |
| Domain health | Domain score based on exception density relative to record count. |

## Impact Simulator

The simulator is intentionally directional. It is not a real MRP engine and does not claim to forecast actual inventory dollars or service-level probability. It converts the current exception set into an executive planning-risk view:

- Lead-time failures increase need-date volatility and service-risk exposure.
- MOQ and lot-size failures increase inventory distortion and excess-order risk.
- Missing approved sources increase sourcing escalation and service exposure.
- Bad safety stock increases buffer risk.
- Broken references increase planning volatility because the system cannot trust planning relationships.

The goal is interview storytelling: show how master-data defects can be translated into operational impact, prioritization, and steward workflow.

More detail: [docs/methodology.md](docs/methodology.md)

## Screenshots

Executive Overview:

![Executive Overview](docs/screenshots/executive-overview.png)

Exception Backlog:

![Exception Backlog](docs/screenshots/exception-backlog.png)

Screenshot notes: [docs/screenshots/README.md](docs/screenshots/README.md)

## Local Setup: Windows PowerShell

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Install frontend dependencies:

```powershell
cd apps\web
npm install
cd ..\..
```

Optional environment files:

- Root backend example: `.env.example`
- Frontend example: `apps/web/.env.example`

## Run The App

Backend:

```powershell
.\.venv\Scripts\python -m uvicorn apps.api.app.main:app --reload
```

Frontend:

```powershell
cd apps\web
npm run dev
```

Open:

- Frontend: http://127.0.0.1:5173
- API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## Seed And Validate

Dirty demo data:

```powershell
.\.venv\Scripts\python -m apps.api.app.seed --dirty --reset
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/validation/run
```

Clean data:

```powershell
.\.venv\Scripts\python -m apps.api.app.seed --clean --reset
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/validation/run
```

The frontend also has a `Seed dirty data + validate` button.

## Demo Flow

Use [docs/demo_script.md](docs/demo_script.md) for a five-minute interview walkthrough.

Short version:

1. Start on Executive Overview and confirm `Backend online`.
2. Click `Seed dirty data + validate`.
3. Explain overall data-quality score, open exceptions, duplicate rate, and referential-integrity failures.
4. Open Domain Health to show where exceptions concentrate.
5. Open Exception Backlog and change one exception status.
6. Open Impact Simulator and explain inventory distortion, service-risk exposure, and planning volatility.
7. Open Golden Master Export and explain clean/export-ready master data.
8. Close with business value: fewer planning surprises, better exception ownership, and clearer prioritization.

## Tests And Validation

Backend tests:

```powershell
.\.venv\Scripts\python -m pytest
```

Frontend production build:

```powershell
cd apps\web
npm run build
```

Whitespace and patch check:

```powershell
git diff --check
```

Current test coverage includes seed generation, validation rules, exception workflow updates, API smoke behavior, golden master exports, and impact simulator estimates.

GitHub Actions runs the backend tests, Python bytecode compilation, frontend production build, and high-severity dependency audit for every pull request and push to `main`.

## Limitations

- Synthetic data only; no customer, supplier, or ERP production data is included.
- SQLite is the local default. PostgreSQL is supported conceptually through `DATABASE_URL`, but Docker Compose is not included yet.
- The rule engine is transparent Python logic, not a configurable enterprise rules DSL.
- The impact simulator is directional and portfolio-oriented. It is not a substitute for SAP IBP, Kinaxis, Oracle Planning, o9, Blue Yonder, or a real MRP engine.
- No production authentication, authorization, audit log, or row-level access model is implemented.
- Golden master exports are simple CSV extracts, not governed publishing workflows.

## Roadmap

- Docker Compose for API, web, and PostgreSQL.
- Alembic migrations.
- Scenario-based impact simulator inputs.
- Better steward assignment and exception history.
- Domain-specific golden master export filters.
- Additional screenshots for every page.

## Interview Talking Points

- "I treated master data quality as an operational planning problem, not only a data-cleaning problem."
- "The rule engine is transparent so business users can understand why an exception exists."
- "The exception backlog connects analytics to ownership and workflow."
- "The simulator is deliberately directional; I label assumptions instead of pretending this is a full MRP engine."
- "This demonstrates full-stack analytics product thinking: data modeling, validation logic, API design, UI storytelling, test coverage, and executive framing."

## Portfolio Bullets

- Built a full-stack Supply Chain Master Data Governance Control Tower with FastAPI, SQLAlchemy, React, Vite, and TypeScript.
- Generated synthetic ERP-style material, supplier, plant, source-list, and BOM data with intentional quality defects.
- Implemented validation rules for completeness, duplicates, referential integrity, planning parameters, stale records, approved sources, and BOM consistency.
- Converted rule failures into steward-owned workflow exceptions with severity, business impact, owner, status, and timestamps.
- Designed an executive control tower UI with KPI cards, domain health, exception backlog, rule catalog, impact simulation, and golden master exports.
- Added backend tests, frontend build validation, documented methodology, and interview-ready demo materials.
