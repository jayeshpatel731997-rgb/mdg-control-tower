# Five-Minute Demo Script

Use this script for recruiter screens, hiring-manager interviews, portfolio walkthroughs, or GitHub demo videos. Keep the pacing tight and business-focused.

## 0:00 - 0:30 Opening

Start on the Executive Overview page.

Say:

"This is mdg-control-tower, a Supply Chain Master Data Governance Control Tower. The core idea is that bad ERP master data creates bad planning. The app validates synthetic material, supplier, plant, source-list, BOM, and planning-parameter data, creates steward workflow exceptions, and estimates downstream impact on inventory, service risk, and planning volatility."

Point out:

- `Backend online`
- Synthetic ERP master data label
- `Seed dirty data + validate`

## 0:30 - 1:20 Executive Overview

Click `Seed dirty data + validate` if the dashboard is empty or stale.

Explain:

- Overall data-quality score summarizes current exception severity.
- Open exceptions show steward workload.
- High-severity exceptions identify defects most likely to disrupt planning.
- Duplicate rate highlights split master records.
- Referential-integrity failures show broken links across materials, suppliers, plants, and BOMs.

Say:

"This view is for an operations leader or analytics manager. It does not ask them to inspect raw tables first. It starts with risk: what is broken, how severe is it, and why should supply chain care?"

## 1:20 - 2:00 Domain Health

Open Domain Health.

Explain:

- Materials, suppliers, plants, supplier-material relationships, and BOMs each have record counts and exception density.
- Domain health helps prioritize data stewardship by business area.
- A low score means the domain has a higher exception load relative to the number of records.

Say:

"If supplier-material relationships are unhealthy, planning may not trust approved sources, lead times, MOQs, or lot sizes. That becomes sourcing escalation and service risk."

## 2:00 - 3:00 Exception Backlog

Open Exception Backlog.

Point out the columns:

- Severity
- Domain
- Failed rule
- Business impact
- Owner
- Status
- Created date

Change one status, for example from `open` to `assigned` or `in_review`.

Say:

"The point is not only to detect bad data. The point is to operationalize it. Every exception has a rule, business impact, owner, and workflow state so the backlog can be managed like real governance work."

## 3:00 - 3:45 Rule Catalog

Open Rule Catalog.

Explain:

- Rules are transparent and business-readable.
- Each rule maps to severity and business impact.
- Categories include completeness, duplicates, referential integrity, planning parameters, approved source coverage, stale records, and BOM consistency.

Say:

"This makes the governance model explainable. A planner or data steward can see why something failed and what planning impact it creates."

## 3:45 - 4:30 Impact Simulator

Open Impact Simulator.

Explain:

- Inventory distortion is driven by MOQ, lot size, safety stock, and lead-time defects.
- Service-risk exposure is driven by missing approved sources, bad lead times, and broken references.
- Planning volatility summarizes how noisy or unreliable planning output may become.

Say:

"This is directional, not a real MRP engine. I label it honestly. The value is prioritization: it translates master-data defects into operational risk."

## 4:30 - 5:00 Golden Master Export And Close

Open Golden Master Export.

Explain:

- Exports provide cleaned CSV extracts for materials, suppliers, BOMs, and source lists.
- The demo excludes unresolved high and critical records where record keys match validation exceptions.
- This is not a production publishing workflow; it is an MVP demonstration of clean/export-ready master data.

Close with:

"The business value is fewer planning surprises, clearer data ownership, and better prioritization. As an analytics product, this shows the full path from data modeling and validation to API design, workflow UX, executive KPIs, tests, and honest methodology documentation."

