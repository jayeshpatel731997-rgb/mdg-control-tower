# Methodology

This document explains how mdg-control-tower models synthetic ERP-style master data, creates dirty-data scenarios, scores quality, and estimates planning impact.

## Synthetic ERP-Style Data Design

The seed generator creates a small but realistic master-data footprint:

- Finished goods, raw materials, and packaging materials.
- Active suppliers with country and quality attributes.
- Plants/sites with region and timezone.
- Supplier-material relationships that behave like simplified source-list or purchasing-info records.
- BOM rows linking finished goods to components.

The data is intentionally compact so the demo can be understood in a few minutes. It is not generated from or modeled after any real company.

## Dirty-Data Scenarios

Dirty seed data introduces common ERP and planning-data defects:

- Duplicate material numbers.
- Duplicate supplier numbers.
- Missing material descriptions, UOMs, planner owners, supplier names, and supplier country fields.
- Negative or missing safety stock.
- Broken material, supplier, and plant references in source-list records.
- Invalid lead times, including negative and extreme values.
- Invalid MOQ and lot-size relationships.
- Expired approved-source records.
- BOM component references that do not exist.
- Recursive BOM rows.
- Invalid BOM quantity and scrap values.
- Stale records not reviewed within the configured window.

The design goal is to create visible failures across master-data domains without needing paid APIs or external systems.

## Validation Rule Categories

Rules are defined in `packages/rule_engine/rules.py` and executed by `packages/rule_engine/engine.py`.

Categories:

- Completeness: required fields are populated.
- Duplicates: business keys are not repeated.
- Referential integrity: source-list and BOM references exist.
- Planning parameters: lead time, MOQ, lot size, and safety stock are plausible.
- Approved source coverage: externally sourced active materials have approved supply.
- Staleness: records have been reviewed within 365 days.
- BOM consistency: BOM rows are not recursive and have valid quantity and scrap values.

## Severity Scoring

Rule severity is assigned by expected planning impact:

- `critical`: defects that can break planning relationships or split master records, such as duplicate business keys, missing source-list references, missing approved sources, and broken BOM references.
- `high`: defects that can distort planning results or create significant planner rework, such as invalid lead time, MOQ, lot size, material completeness, supplier completeness, and BOM consistency issues.
- `medium`: defects that matter for governance and reporting but are less likely to immediately break planning, such as stale records and plant completeness.

Severity is rule metadata, not a statistical prediction.

## Data-Quality Score Calculation

The frontend calculates the executive data-quality score from current exception severity:

```text
score = 100
  - (critical_exceptions * 4)
  - (high_noncritical_exceptions * 1.2)
  - (medium_exceptions * 0.5)
```

The result is rounded and clamped at zero. The score is designed for demo readability and prioritization. It is not an enterprise DQ index.

## Domain Health Logic

Domain health compares exception count with record count by domain:

```text
domain_score = 100 - ((domain_exceptions / domain_records) * 18)
```

The score is rounded and clamped at zero. This creates a quick visual signal for where stewardship workload concentrates.

## Impact Simulator Assumptions

The impact simulator reads current validation exceptions and master data. It calculates:

- Lead-time failures from `SRC-LT-001`.
- MOQ and lot-size failures from `SRC-MOQ-001`.
- Approved-source failures from `SRC-APPROVED-001`.
- Safety-stock failures from `MAT-COMPLETE-001` where the failed field is `safety_stock`.
- Referential failures from `SRC-REF-001` and `BOM-REF-001`.
- Critical failures from exception severity.

Directional outputs:

- Inventory distortion percent: base value plus weighted MOQ, safety-stock, and lead-time failures.
- Service-risk exposure percent: base value plus weighted approved-source, lead-time, and referential failures.
- Planning volatility index: base value plus weighted critical, lead-time, MOQ, and referential failures.
- Estimated excess inventory units: based on average positive MOQ and safety stock.
- Estimated stockout-risk units: based on average positive safety stock and risk-driving exception counts.

The formulas are deliberately simple and documented in `packages/impact_simulator/simulator.py`.

## Why This Is Not A Real MRP Engine

The simulator does not calculate planned orders, pegging, supply-demand netting, projected available balance, capacity constraints, supplier calendars, forecast consumption, service-level probability, or financial inventory valuation.

It is directional because the portfolio goal is to show how master-data failures can be translated into operational risk. Production MRP or supply planning would require transactional demand, inventory, purchase orders, production orders, calendars, constraints, lead-time distributions, and service policies.

The app is honest about that boundary: it demonstrates governance analytics and prioritization, not full planning optimization.

