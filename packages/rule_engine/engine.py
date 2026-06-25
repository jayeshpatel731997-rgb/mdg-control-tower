from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from apps.api.app.models import BOM, Material, Plant, Supplier, SupplierMaterial, ValidationException
from packages.rule_engine.rules import RULE_CATALOG


RULES_BY_CODE = {rule["code"]: rule for rule in RULE_CATALOG}
STALE_AFTER_DAYS = 365
EXTERNALLY_SOURCED_TYPES = {"raw_material", "packaging"}


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


@dataclass(frozen=True)
class ValidationResult:
    severity: str
    domain: str
    record_key: str
    field: str | None
    rule_code: str
    rule_name: str
    message: str
    business_impact: str
    owner: str | None


def result(
    *,
    rule_code: str,
    record_key: str,
    field: str | None,
    message: str,
    owner: str | None = None,
    domain: str | None = None,
    severity: str | None = None,
) -> ValidationResult:
    rule = RULES_BY_CODE[rule_code]
    return ValidationResult(
        severity=severity or rule["severity"],
        domain=domain or rule["domain"],
        record_key=record_key,
        field=field,
        rule_code=rule_code,
        rule_name=rule["name"],
        message=message,
        business_impact=rule["business_impact"],
        owner=owner,
    )


def run_validation(db: Session) -> list[ValidationResult]:
    materials = list(db.scalars(select(Material)))
    suppliers = list(db.scalars(select(Supplier)))
    plants = list(db.scalars(select(Plant)))
    supplier_materials = list(db.scalars(select(SupplierMaterial)))
    boms = list(db.scalars(select(BOM)))

    results: list[ValidationResult] = []
    results.extend(validate_materials(materials, supplier_materials))
    results.extend(validate_suppliers(suppliers))
    results.extend(validate_plants(plants))
    results.extend(validate_supplier_materials(supplier_materials, materials, suppliers, plants))
    results.extend(validate_boms(boms, materials, plants))
    results.extend(validate_stale_records(materials, suppliers, plants, supplier_materials))
    return results


def validate_materials(
    materials: Iterable[Material], supplier_materials: Iterable[SupplierMaterial]
) -> list[ValidationResult]:
    material_list = list(materials)
    results: list[ValidationResult] = []
    for material in material_list:
        record_key = material.material_number or f"material_id:{material.id}"
        required_fields = {
            "material_number": material.material_number,
            "description": material.description,
            "material_type": material.material_type,
            "base_uom": material.base_uom,
            "planner_owner": material.planner_owner,
        }
        for field, value in required_fields.items():
            if value in (None, ""):
                results.append(
                    result(
                        rule_code="MAT-COMPLETE-001",
                        record_key=record_key,
                        field=field,
                        message=f"Material {record_key} is missing {field}.",
                        owner=material.planner_owner,
                    )
                )
        if material.safety_stock is None or material.safety_stock < 0:
            results.append(
                result(
                    rule_code="MAT-COMPLETE-001",
                    record_key=record_key,
                    field="safety_stock",
                    message=f"Material {record_key} has invalid safety stock.",
                    owner=material.planner_owner,
                )
            )

    results.extend(
        duplicate_results(
            values=[m.material_number for m in material_list],
            domain_key="materials",
            rule_code="MAT-DUP-001",
            field="material_number",
            noun="Material number",
        )
    )

    approved_sources = {
        source.material_number
        for source in supplier_materials
        if source.approved_source and source.status == "active"
    }
    for material in material_list:
        requires_approved_source = material.material_type in EXTERNALLY_SOURCED_TYPES
        if (
            material.status == "active"
            and requires_approved_source
            and material.material_number not in approved_sources
        ):
            results.append(
                result(
                    rule_code="SRC-APPROVED-001",
                    record_key=material.material_number or f"material_id:{material.id}",
                    field="approved_source",
                    message=f"Active material {material.material_number} has no approved source.",
                    owner=material.planner_owner,
                )
            )
    return results


def validate_suppliers(suppliers: Iterable[Supplier]) -> list[ValidationResult]:
    supplier_list = list(suppliers)
    results: list[ValidationResult] = []
    for supplier in supplier_list:
        record_key = supplier.supplier_number or f"supplier_id:{supplier.id}"
        required_fields = {
            "supplier_number": supplier.supplier_number,
            "name": supplier.name,
            "country": supplier.country,
            "status": supplier.status,
            "quality_rating": supplier.quality_rating,
        }
        for field, value in required_fields.items():
            if value in (None, ""):
                results.append(
                    result(
                        rule_code="SUP-COMPLETE-001",
                        record_key=record_key,
                        field=field,
                        message=f"Supplier {record_key} is missing {field}.",
                    )
                )
    results.extend(
        duplicate_results(
            values=[s.supplier_number for s in supplier_list],
            domain_key="suppliers",
            rule_code="SUP-DUP-001",
            field="supplier_number",
            noun="Supplier number",
        )
    )
    return results


def validate_plants(plants: Iterable[Plant]) -> list[ValidationResult]:
    results: list[ValidationResult] = []
    for plant in plants:
        record_key = plant.plant_code or f"plant_id:{plant.id}"
        required_fields = {
            "plant_code": plant.plant_code,
            "name": plant.name,
            "region": plant.region,
            "timezone": plant.timezone,
            "status": plant.status,
        }
        for field, value in required_fields.items():
            if value in (None, ""):
                results.append(
                    result(
                        rule_code="PLT-COMPLETE-001",
                        record_key=record_key,
                        field=field,
                        message=f"Plant {record_key} is missing {field}.",
                    )
                )
    return results


def validate_supplier_materials(
    supplier_materials: Iterable[SupplierMaterial],
    materials: Iterable[Material],
    suppliers: Iterable[Supplier],
    plants: Iterable[Plant],
) -> list[ValidationResult]:
    material_numbers = {m.material_number for m in materials if m.material_number}
    supplier_numbers = {s.supplier_number for s in suppliers if s.supplier_number}
    plant_codes = {p.plant_code for p in plants if p.plant_code}
    results: list[ValidationResult] = []

    for source in supplier_materials:
        record_key = source_record_key(source)
        if source.material_number not in material_numbers:
            results.append(
                result(
                    rule_code="SRC-REF-001",
                    record_key=record_key,
                    field="material_number",
                    message=f"Source {record_key} references missing material.",
                    owner=source.owner,
                )
            )
        if source.supplier_number not in supplier_numbers:
            results.append(
                result(
                    rule_code="SRC-REF-001",
                    record_key=record_key,
                    field="supplier_number",
                    message=f"Source {record_key} references missing supplier.",
                    owner=source.owner,
                )
            )
        if source.plant_code not in plant_codes:
            results.append(
                result(
                    rule_code="SRC-REF-001",
                    record_key=record_key,
                    field="plant_code",
                    message=f"Source {record_key} references missing plant.",
                    owner=source.owner,
                )
            )
        if source.lead_time_days is None or source.lead_time_days <= 0 or source.lead_time_days > 365:
            results.append(
                result(
                    rule_code="SRC-LT-001",
                    record_key=record_key,
                    field="lead_time_days",
                    message=f"Source {record_key} has invalid lead time {source.lead_time_days}.",
                    owner=source.owner,
                )
            )
        if source.moq is None or source.moq <= 0:
            results.append(
                result(
                    rule_code="SRC-MOQ-001",
                    record_key=record_key,
                    field="moq",
                    message=f"Source {record_key} has invalid MOQ {source.moq}.",
                    owner=source.owner,
                )
            )
        if source.lot_size is None or source.lot_size <= 0:
            results.append(
                result(
                    rule_code="SRC-MOQ-001",
                    record_key=record_key,
                    field="lot_size",
                    message=f"Source {record_key} has invalid lot size {source.lot_size}.",
                    owner=source.owner,
                )
            )
        if source.moq and source.lot_size and source.lot_size < source.moq:
            results.append(
                result(
                    rule_code="SRC-MOQ-001",
                    record_key=record_key,
                    field="lot_size",
                    message=f"Source {record_key} lot size is below MOQ.",
                    owner=source.owner,
                )
            )
        if source.approved_source and source.valid_until and source.valid_until < date.today():
            results.append(
                result(
                    rule_code="SRC-APPROVED-001",
                    record_key=record_key,
                    field="valid_until",
                    message=f"Approved source {record_key} expired on {source.valid_until}.",
                    owner=source.owner,
                    severity="high",
                )
            )
    return results


def validate_boms(
    boms: Iterable[BOM], materials: Iterable[Material], plants: Iterable[Plant]
) -> list[ValidationResult]:
    material_numbers = {m.material_number for m in materials if m.material_number}
    plant_codes = {p.plant_code for p in plants if p.plant_code}
    results: list[ValidationResult] = []

    for bom in boms:
        record_key = bom_record_key(bom)
        if bom.parent_material_number not in material_numbers:
            results.append(
                result(
                    rule_code="BOM-REF-001",
                    record_key=record_key,
                    field="parent_material_number",
                    message=f"BOM {record_key} references missing parent material.",
                )
            )
        if bom.component_material_number not in material_numbers:
            results.append(
                result(
                    rule_code="BOM-REF-001",
                    record_key=record_key,
                    field="component_material_number",
                    message=f"BOM {record_key} references missing component material.",
                )
            )
        if bom.plant_code not in plant_codes:
            results.append(
                result(
                    rule_code="BOM-REF-001",
                    record_key=record_key,
                    field="plant_code",
                    message=f"BOM {record_key} references missing plant.",
                )
            )
        if bom.parent_material_number == bom.component_material_number:
            results.append(
                result(
                    rule_code="BOM-CONSIST-001",
                    record_key=record_key,
                    field="component_material_number",
                    message=f"BOM {record_key} is recursive.",
                )
            )
        if bom.quantity_per is None or bom.quantity_per <= 0:
            results.append(
                result(
                    rule_code="BOM-CONSIST-001",
                    record_key=record_key,
                    field="quantity_per",
                    message=f"BOM {record_key} has invalid quantity per assembly.",
                )
            )
        if bom.scrap_percent is None or bom.scrap_percent < 0 or bom.scrap_percent > 100:
            results.append(
                result(
                    rule_code="BOM-CONSIST-001",
                    record_key=record_key,
                    field="scrap_percent",
                    message=f"BOM {record_key} has invalid scrap percent.",
                )
            )
    return results


def validate_stale_records(
    materials: Iterable[Material],
    suppliers: Iterable[Supplier],
    plants: Iterable[Plant],
    supplier_materials: Iterable[SupplierMaterial],
) -> list[ValidationResult]:
    cutoff = date.today() - timedelta(days=STALE_AFTER_DAYS)
    checks = [
        ("materials", "material_number", materials),
        ("suppliers", "supplier_number", suppliers),
        ("plants", "plant_code", plants),
        ("supplier_materials", None, supplier_materials),
    ]
    results: list[ValidationResult] = []
    for domain, key_field, records in checks:
        for record in records:
            reviewed = getattr(record, "last_reviewed_at", None)
            if reviewed and reviewed < cutoff:
                record_key = (
                    source_record_key(record)
                    if domain == "supplier_materials"
                    else getattr(record, key_field) or f"{domain}_id:{record.id}"
                )
                results.append(
                    result(
                        rule_code="STALE-001",
                        record_key=record_key,
                        field="last_reviewed_at",
                        message=f"{domain} record {record_key} was last reviewed on {reviewed}.",
                        owner=getattr(record, "planner_owner", None) or getattr(record, "owner", None),
                        domain=domain,
                    )
                )
    return results


def duplicate_results(
    *, values: list[str | None], domain_key: str, rule_code: str, field: str, noun: str
) -> list[ValidationResult]:
    counts = Counter(value for value in values if value)
    return [
        result(
            rule_code=rule_code,
            record_key=value,
            field=field,
            message=f"{noun} {value} appears {count} times.",
            domain=domain_key,
        )
        for value, count in counts.items()
        if count > 1
    ]


def source_record_key(source: SupplierMaterial) -> str:
    return f"{source.material_number or 'MISSING'}|{source.supplier_number or 'MISSING'}|{source.plant_code or 'MISSING'}"


def bom_record_key(bom: BOM) -> str:
    return (
        f"{bom.parent_material_number or 'MISSING'}>"
        f"{bom.component_material_number or 'MISSING'}@{bom.plant_code or 'MISSING'}"
    )


def build_exception_model(result_item: ValidationResult) -> ValidationException:
    now = utc_now()
    return ValidationException(
        severity=result_item.severity,
        domain=result_item.domain,
        record_key=result_item.record_key,
        field=result_item.field,
        rule_code=result_item.rule_code,
        rule_name=result_item.rule_name,
        message=result_item.message,
        business_impact=result_item.business_impact,
        owner=result_item.owner,
        status="open",
        created_at=now,
        updated_at=now,
    )
