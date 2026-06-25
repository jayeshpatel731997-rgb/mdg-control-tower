from __future__ import annotations

from datetime import UTC, date, datetime

from sqlalchemy import Boolean, Date, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from apps.api.app.database import Base


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


class Material(Base):
    __tablename__ = "materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    material_number: Mapped[str | None] = mapped_column(String(40), index=True)
    description: Mapped[str | None] = mapped_column(String(255))
    material_type: Mapped[str | None] = mapped_column(String(40), index=True)
    base_uom: Mapped[str | None] = mapped_column(String(12))
    status: Mapped[str] = mapped_column(String(30), default="active", index=True)
    planner_owner: Mapped[str | None] = mapped_column(String(120), index=True)
    safety_stock: Mapped[int | None] = mapped_column(Integer)
    standard_cost: Mapped[float | None] = mapped_column(Float)
    last_reviewed_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class Supplier(Base):
    __tablename__ = "suppliers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    supplier_number: Mapped[str | None] = mapped_column(String(40), index=True)
    name: Mapped[str | None] = mapped_column(String(255))
    country: Mapped[str | None] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(30), default="active", index=True)
    quality_rating: Mapped[float | None] = mapped_column(Float)
    last_reviewed_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class Plant(Base):
    __tablename__ = "plants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plant_code: Mapped[str | None] = mapped_column(String(20), index=True)
    name: Mapped[str | None] = mapped_column(String(255))
    region: Mapped[str | None] = mapped_column(String(80))
    timezone: Mapped[str | None] = mapped_column(String(80))
    status: Mapped[str] = mapped_column(String(30), default="active", index=True)
    last_reviewed_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class SupplierMaterial(Base):
    __tablename__ = "supplier_materials"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    material_number: Mapped[str | None] = mapped_column(String(40), index=True)
    supplier_number: Mapped[str | None] = mapped_column(String(40), index=True)
    plant_code: Mapped[str | None] = mapped_column(String(20), index=True)
    approved_source: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    lead_time_days: Mapped[int | None] = mapped_column(Integer)
    moq: Mapped[int | None] = mapped_column(Integer)
    lot_size: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(30), default="active", index=True)
    owner: Mapped[str | None] = mapped_column(String(120), index=True)
    valid_until: Mapped[date | None] = mapped_column(Date)
    last_reviewed_at: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class BOM(Base):
    __tablename__ = "boms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    parent_material_number: Mapped[str | None] = mapped_column(String(40), index=True)
    component_material_number: Mapped[str | None] = mapped_column(String(40), index=True)
    plant_code: Mapped[str | None] = mapped_column(String(20), index=True)
    quantity_per: Mapped[float | None] = mapped_column(Float)
    scrap_percent: Mapped[float | None] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String(30), default="active", index=True)
    valid_from: Mapped[date | None] = mapped_column(Date)
    valid_until: Mapped[date | None] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)


class ValidationException(Base):
    __tablename__ = "validation_exceptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    severity: Mapped[str] = mapped_column(String(20), index=True)
    domain: Mapped[str] = mapped_column(String(80), index=True)
    record_key: Mapped[str] = mapped_column(String(255), index=True)
    field: Mapped[str | None] = mapped_column(String(120))
    rule_code: Mapped[str] = mapped_column(String(80), index=True)
    rule_name: Mapped[str] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(Text)
    business_impact: Mapped[str] = mapped_column(Text)
    owner: Mapped[str | None] = mapped_column(String(120), index=True)
    status: Mapped[str] = mapped_column(String(30), default="open", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime)
