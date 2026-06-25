# Screenshots

All screenshots use synthetic ERP-style demo data. They should not be described as real company data, live ERP output, or production operational metrics.

## Current Screenshots

### `executive-overview.png`

Shows the main control tower landing page:

- Backend connection status.
- Synthetic data labeling.
- Executive KPI cards.
- Domain health summary.
- Priority exception preview.

This screenshot proves that the frontend connects to FastAPI and turns validation results into an executive data-quality story.

### `exception-backlog.png`

Shows the steward workflow table:

- Severity.
- Domain.
- Failed rule.
- Business impact.
- Owner.
- Workflow status.
- Created date.

This screenshot proves that validation exceptions are visible, business-readable, and actionable through status updates.

## Recommended GitHub Display Order

1. `executive-overview.png`
2. `exception-backlog.png`
3. Add `domain-health.png` after capturing the Domain Health page.
4. Add `impact-simulator.png` after capturing the Impact Simulator page.
5. Add `golden-master-export.png` after capturing the export page.
6. Add `rule-catalog.png` if the README needs a rule transparency example.

## Capture Guidance

Before capturing:

1. Start the backend and frontend.
2. Seed dirty synthetic data.
3. Run validation.
4. Confirm `Backend online` is visible.

Use a desktop viewport around `1440x1000` for consistent GitHub display.
