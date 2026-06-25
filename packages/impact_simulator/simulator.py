from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from math import ceil

from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.app.models import Material, SupplierMaterial, ValidationException


@dataclass(frozen=True)
class ImpactSummary:
    inventory_distortion_percent: float
    service_risk_exposure_percent: float
    planning_volatility_index: float
    impacted_materials: int
    estimated_excess_inventory_units: int
    estimated_stockout_risk_units: int
    drivers: list[dict[str, object]]
    generated_at: datetime


def simulate_master_data_impact(db: Session) -> ImpactSummary:
    exceptions = list(db.scalars(select(ValidationException)))
    materials = list(db.scalars(select(Material)))
    sources = list(db.scalars(select(SupplierMaterial)))

    material_count = max(len({m.material_number for m in materials if m.material_number}), 1)
    impacted_keys = {exception.record_key.split("|")[0] for exception in exceptions}

    lead_time_failures = count_rules(exceptions, "SRC-LT-001")
    moq_failures = count_rules(exceptions, "SRC-MOQ-001")
    source_failures = count_rules(exceptions, "SRC-APPROVED-001")
    safety_stock_failures = sum(
        1
        for exception in exceptions
        if exception.rule_code == "MAT-COMPLETE-001" and exception.field == "safety_stock"
    )
    referential_failures = count_rules(exceptions, "SRC-REF-001") + count_rules(exceptions, "BOM-REF-001")
    critical_failures = sum(1 for exception in exceptions if exception.severity == "critical")

    avg_safety_stock = average_positive([m.safety_stock for m in materials])
    avg_moq = average_positive([s.moq for s in sources])

    estimated_excess_inventory_units = ceil((moq_failures * avg_moq * 0.35) + (safety_stock_failures * avg_safety_stock))
    estimated_stockout_risk_units = ceil((lead_time_failures + source_failures + referential_failures) * avg_safety_stock * 0.45)

    inventory_distortion = clamp(
        8 + (moq_failures * 7) + (safety_stock_failures * 9) + (lead_time_failures * 4),
        0,
        95,
    )
    service_risk = clamp(
        6 + (source_failures * 10) + (lead_time_failures * 8) + (referential_failures * 6),
        0,
        98,
    )
    planning_volatility = clamp(
        20
        + (critical_failures * 5)
        + (lead_time_failures * 8)
        + (moq_failures * 4)
        + (referential_failures * 5),
        0,
        100,
    )

    drivers = [
        {
            "driver": "Lead time quality",
            "rule_code": "SRC-LT-001",
            "exceptions": lead_time_failures,
            "impact": "Need dates, expedite signals, and supplier commit dates become unreliable.",
        },
        {
            "driver": "MOQ and lot sizing",
            "rule_code": "SRC-MOQ-001",
            "exceptions": moq_failures,
            "impact": "Purchase quantities can inflate inventory or create infeasible order proposals.",
        },
        {
            "driver": "Approved source coverage",
            "rule_code": "SRC-APPROVED-001",
            "exceptions": source_failures,
            "impact": "Materials without trusted sources create sourcing escalations and service exposure.",
        },
        {
            "driver": "Safety stock quality",
            "rule_code": "MAT-COMPLETE-001",
            "exceptions": safety_stock_failures,
            "impact": "Bad buffers hide shortage risk or create avoidable working-capital load.",
        },
        {
            "driver": "Referential integrity",
            "rule_code": "SRC-REF-001/BOM-REF-001",
            "exceptions": referential_failures,
            "impact": "Broken material, supplier, plant, or BOM links make planning output incomplete.",
        },
    ]

    return ImpactSummary(
        inventory_distortion_percent=round(inventory_distortion, 1),
        service_risk_exposure_percent=round(service_risk, 1),
        planning_volatility_index=round(planning_volatility, 1),
        impacted_materials=min(len(impacted_keys), material_count),
        estimated_excess_inventory_units=estimated_excess_inventory_units,
        estimated_stockout_risk_units=estimated_stockout_risk_units,
        drivers=drivers,
        generated_at=datetime.now(UTC).replace(tzinfo=None),
    )


def count_rules(exceptions: list[ValidationException], rule_code: str) -> int:
    return sum(1 for exception in exceptions if exception.rule_code == rule_code)


def average_positive(values: list[int | None]) -> float:
    positive = [value for value in values if value is not None and value > 0]
    if not positive:
        return 100.0
    return sum(positive) / len(positive)


def clamp(value: float, minimum: float, maximum: float) -> float:
    return max(minimum, min(maximum, value))
