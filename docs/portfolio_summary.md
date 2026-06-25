# Portfolio Summary

## Short Description

Built mdg-control-tower, a full-stack Supply Chain Master Data Governance Control Tower that validates synthetic ERP-style master data, creates steward-owned data-quality exceptions, and estimates downstream planning impact on inventory distortion, service risk, and planning volatility.

## Resume Bullets

- Designed and built a FastAPI, SQLAlchemy, React, Vite, and TypeScript analytics product for supply chain master data governance.
- Generated synthetic ERP-style material, supplier, plant, BOM, and source-list data with realistic clean and dirty scenarios.
- Implemented a transparent Python rule engine for completeness, duplicates, referential integrity, lead time, MOQ, lot size, safety stock, approved-source coverage, stale records, and BOM consistency.
- Converted validation failures into workflow exceptions with severity, business impact, owner, status, and timestamps.
- Built an executive dashboard showing data-quality score, exception backlog, duplicate rate, referential-integrity failures, domain health, and directional planning-impact metrics.
- Added CSV golden master exports, backend tests, frontend build validation, methodology docs, screenshots, and a five-minute interview demo script.

## LinkedIn/GitHub Post Draft

I built mdg-control-tower, a Supply Chain Master Data Governance Control Tower for a portfolio analytics project.

The product story: bad ERP master data creates bad planning. The app validates synthetic material, supplier, plant, BOM, source-list, and planning-parameter data; creates steward-owned exceptions; and estimates directional impact on inventory distortion, service-risk exposure, and planning volatility.

Stack: FastAPI, SQLAlchemy, SQLite/PostgreSQL-ready persistence, Python rule engine, React, Vite, TypeScript, pytest.

This is synthetic data and a local MVP, not a production ERP integration. The goal is to demonstrate analytics product thinking: data modeling, validation logic, workflow design, executive KPI storytelling, test coverage, and honest methodology documentation.

