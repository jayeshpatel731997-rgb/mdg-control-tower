from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


WorkflowStatus = Literal["open", "assigned", "in_review", "approved", "rejected", "resolved"]


class OrmModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class MaterialOut(OrmModel):
    id: int
    material_number: str | None
    description: str | None
    material_type: str | None
    base_uom: str | None
    status: str
    planner_owner: str | None
    safety_stock: int | None
    standard_cost: float | None
    last_reviewed_at: date | None


class SupplierOut(OrmModel):
    id: int
    supplier_number: str | None
    name: str | None
    country: str | None
    status: str
    quality_rating: float | None
    last_reviewed_at: date | None


class PlantOut(OrmModel):
    id: int
    plant_code: str | None
    name: str | None
    region: str | None
    timezone: str | None
    status: str
    last_reviewed_at: date | None


class SupplierMaterialOut(OrmModel):
    id: int
    material_number: str | None
    supplier_number: str | None
    plant_code: str | None
    approved_source: bool
    lead_time_days: int | None
    moq: int | None
    lot_size: int | None
    status: str
    owner: str | None
    valid_until: date | None
    last_reviewed_at: date | None


class BOMOut(OrmModel):
    id: int
    parent_material_number: str | None
    component_material_number: str | None
    plant_code: str | None
    quantity_per: float | None
    scrap_percent: float | None
    status: str
    valid_from: date | None
    valid_until: date | None


class ValidationExceptionOut(OrmModel):
    id: int
    severity: str
    domain: str
    record_key: str
    field: str | None
    rule_code: str
    rule_name: str
    message: str
    business_impact: str
    owner: str | None
    status: str
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None


class ExceptionStatusUpdate(BaseModel):
    status: WorkflowStatus
    owner: str | None = Field(default=None, max_length=120)


class SeedResponse(BaseModel):
    mode: Literal["clean", "dirty"]
    reset: bool
    counts: dict[str, int]


class ValidationRunResponse(BaseModel):
    exceptions_created: int
    by_severity: dict[str, int]
    by_domain: dict[str, int]


class RuleCatalogItem(BaseModel):
    code: str
    name: str
    domain: str
    severity: str
    description: str
    business_impact: str


class ImpactDriver(BaseModel):
    driver: str
    rule_code: str
    exceptions: int
    impact: str


class ImpactSummaryOut(BaseModel):
    inventory_distortion_percent: float
    service_risk_exposure_percent: float
    planning_volatility_index: float
    impacted_materials: int
    estimated_excess_inventory_units: int
    estimated_stockout_risk_units: int
    drivers: list[ImpactDriver]
    generated_at: datetime
