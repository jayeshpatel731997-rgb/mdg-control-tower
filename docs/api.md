# API Endpoint List

Base URL for local development: `http://127.0.0.1:8000`

## Platform

- `GET /health` - Service health check.

## Seed And Validation

- `POST /seed?dirty=true&reset=true` - Load synthetic seed data.
- `POST /validation/run` - Clear previous validation exceptions and run the rule engine.
- `GET /rules` - Return rule catalog metadata.

## Master Data

- `GET /materials` - List materials.
- `GET /suppliers` - List suppliers.
- `GET /plants` - List plants.
- `GET /supplier-materials` - List supplier-material source-list records.
- `GET /boms` - List BOM rows.

## Exceptions And Workflow

- `GET /exceptions` - List validation exceptions. Optional filters: `status`, `domain`, `severity`.
- `PATCH /exceptions/{exception_id}/status` - Update workflow status and optional owner.

Valid workflow statuses:

- `open`
- `assigned`
- `in_review`
- `approved`
- `rejected`
- `resolved`

Example payload:

```json
{
  "status": "assigned",
  "owner": "Avery Chen"
}
```

## KPIs

- `GET /kpis/data-quality-health` - Return executive health counts for the control tower.

## Impact Simulator

- `GET /impact-simulator/summary` - Return directional estimates for inventory distortion, service-risk exposure, planning volatility, impacted materials, estimated excess inventory units, estimated stockout-risk units, and impact drivers.

The impact simulator uses synthetic validation exceptions and simple directional scoring. It is intended for demo storytelling, not production financial forecasting.

## Golden Master Exports

- `GET /exports/golden-master/materials.csv` - Download cleaned material extract.
- `GET /exports/golden-master/suppliers.csv` - Download cleaned supplier extract.
- `GET /exports/golden-master/boms.csv` - Download cleaned BOM extract.
- `GET /exports/golden-master/source-lists.csv` - Download cleaned source-list extract.

Exports exclude records whose domain-specific record key matches unresolved critical or high-severity exceptions.
