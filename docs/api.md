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

