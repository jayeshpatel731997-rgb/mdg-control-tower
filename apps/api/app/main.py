from __future__ import annotations

from collections import Counter
from contextlib import asynccontextmanager
from datetime import UTC, datetime
import csv
from io import StringIO

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from apps.api.app.database import get_db, init_db, reset_db
from apps.api.app.models import (
    BOM,
    Material,
    Plant,
    Supplier,
    SupplierMaterial,
    ValidationException,
)
from apps.api.app.schemas import (
    BOMOut,
    ExceptionStatusUpdate,
    ImpactSummaryOut,
    MaterialOut,
    PlantOut,
    RuleCatalogItem,
    SeedResponse,
    SupplierMaterialOut,
    SupplierOut,
    ValidationExceptionOut,
    ValidationRunResponse,
)
from data.seeds.generate_seed_data import seed_database
from packages.impact_simulator import simulate_master_data_impact
from packages.rule_engine.engine import build_exception_model, run_validation
from packages.rule_engine.rules import RULE_CATALOG


def utc_now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="mdg-control-tower API",
    description="Supply Chain Master Data Governance Control Tower backend.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "mdg-control-tower-api"}


@app.post("/seed", response_model=SeedResponse)
def seed(
    dirty: bool = Query(default=True, description="Load dirty demo data when true."),
    reset: bool = Query(default=True, description="Drop and recreate tables before seeding."),
    db: Session = Depends(get_db),
) -> SeedResponse:
    if reset:
        reset_db()
        db.close()
        from apps.api.app.database import SessionLocal

        db = SessionLocal()
    counts = seed_database(db, dirty=dirty)
    return SeedResponse(mode="dirty" if dirty else "clean", reset=reset, counts=counts)


@app.post("/validation/run", response_model=ValidationRunResponse)
def validation_run(db: Session = Depends(get_db)) -> ValidationRunResponse:
    db.execute(delete(ValidationException))
    results = run_validation(db)
    exceptions = [build_exception_model(result) for result in results]
    db.add_all(exceptions)
    db.commit()

    severity_counts = Counter(result.severity for result in results)
    domain_counts = Counter(result.domain for result in results)
    return ValidationRunResponse(
        exceptions_created=len(results),
        by_severity=dict(severity_counts),
        by_domain=dict(domain_counts),
    )


@app.get("/rules", response_model=list[RuleCatalogItem])
def rules() -> list[RuleCatalogItem]:
    return [RuleCatalogItem(**rule) for rule in RULE_CATALOG]


@app.get("/materials", response_model=list[MaterialOut])
def materials(db: Session = Depends(get_db), limit: int = Query(default=100, le=500)) -> list[Material]:
    return list(db.scalars(select(Material).order_by(Material.id).limit(limit)))


@app.get("/suppliers", response_model=list[SupplierOut])
def suppliers(db: Session = Depends(get_db), limit: int = Query(default=100, le=500)) -> list[Supplier]:
    return list(db.scalars(select(Supplier).order_by(Supplier.id).limit(limit)))


@app.get("/plants", response_model=list[PlantOut])
def plants(db: Session = Depends(get_db), limit: int = Query(default=100, le=500)) -> list[Plant]:
    return list(db.scalars(select(Plant).order_by(Plant.id).limit(limit)))


@app.get("/supplier-materials", response_model=list[SupplierMaterialOut])
def supplier_materials(
    db: Session = Depends(get_db), limit: int = Query(default=100, le=500)
) -> list[SupplierMaterial]:
    return list(db.scalars(select(SupplierMaterial).order_by(SupplierMaterial.id).limit(limit)))


@app.get("/boms", response_model=list[BOMOut])
def boms(db: Session = Depends(get_db), limit: int = Query(default=100, le=500)) -> list[BOM]:
    return list(db.scalars(select(BOM).order_by(BOM.id).limit(limit)))


@app.get("/exceptions", response_model=list[ValidationExceptionOut])
def exceptions(
    db: Session = Depends(get_db),
    status: str | None = None,
    domain: str | None = None,
    severity: str | None = None,
    limit: int = Query(default=250, le=1000),
) -> list[ValidationException]:
    stmt = select(ValidationException)
    if status:
        stmt = stmt.where(ValidationException.status == status)
    if domain:
        stmt = stmt.where(ValidationException.domain == domain)
    if severity:
        stmt = stmt.where(ValidationException.severity == severity)
    stmt = stmt.order_by(ValidationException.created_at.desc(), ValidationException.id).limit(limit)
    return list(db.scalars(stmt))


@app.patch("/exceptions/{exception_id}/status", response_model=ValidationExceptionOut)
def update_exception_status(
    exception_id: int, payload: ExceptionStatusUpdate, db: Session = Depends(get_db)
) -> ValidationException:
    exception = db.get(ValidationException, exception_id)
    if exception is None:
        raise HTTPException(status_code=404, detail="Exception not found")

    exception.status = payload.status
    if payload.owner is not None:
        exception.owner = payload.owner
    exception.updated_at = utc_now()
    exception.resolved_at = utc_now() if payload.status == "resolved" else None
    db.commit()
    db.refresh(exception)
    return exception


@app.get("/kpis/data-quality-health")
def data_quality_health(db: Session = Depends(get_db)) -> dict[str, object]:
    total = db.scalar(select(func.count()).select_from(ValidationException)) or 0
    open_total = (
        db.scalar(
            select(func.count())
            .select_from(ValidationException)
            .where(ValidationException.status != "resolved")
        )
        or 0
    )
    critical = (
        db.scalar(
            select(func.count())
            .select_from(ValidationException)
            .where(ValidationException.severity == "critical")
        )
        or 0
    )
    by_severity = {
        severity: count
        for severity, count in db.execute(
            select(ValidationException.severity, func.count()).group_by(ValidationException.severity)
        )
    }
    by_domain = {
        domain: count
        for domain, count in db.execute(
            select(ValidationException.domain, func.count()).group_by(ValidationException.domain)
        )
    }
    return {
        "total_exceptions": total,
        "open_exceptions": open_total,
        "critical_exceptions": critical,
        "by_severity": by_severity,
        "by_domain": by_domain,
        "rule_count": len(RULE_CATALOG),
    }


@app.get("/impact-simulator/summary", response_model=ImpactSummaryOut)
def impact_simulator_summary(db: Session = Depends(get_db)) -> ImpactSummaryOut:
    return ImpactSummaryOut(**simulate_master_data_impact(db).__dict__)


@app.get("/exports/golden-master/{domain}.csv")
def export_golden_master(domain: str, db: Session = Depends(get_db)) -> Response:
    exporters = {
        "materials": (
            Material,
            [
                "material_number",
                "description",
                "material_type",
                "base_uom",
                "status",
                "planner_owner",
                "safety_stock",
            ],
        ),
        "suppliers": (
            Supplier,
            ["supplier_number", "name", "country", "status", "quality_rating"],
        ),
        "boms": (
            BOM,
            [
                "parent_material_number",
                "component_material_number",
                "plant_code",
                "quantity_per",
                "scrap_percent",
                "status",
            ],
        ),
        "source-lists": (
            SupplierMaterial,
            [
                "material_number",
                "supplier_number",
                "plant_code",
                "approved_source",
                "lead_time_days",
                "moq",
                "lot_size",
                "status",
            ],
        ),
    }
    if domain not in exporters:
        raise HTTPException(status_code=404, detail="Unsupported export domain")

    model, columns = exporters[domain]
    records = list(db.scalars(select(model).order_by(model.id)))
    exception_records = list(db.scalars(select(ValidationException)))
    blocked_keys = {
        exception.record_key
        for exception in exception_records
        if exception.status != "resolved" and exception.severity in {"critical", "high"}
    }

    clean_records = [
        record for record in records if export_record_key(domain, record) not in blocked_keys
    ]
    buffer = StringIO()
    writer = csv.DictWriter(buffer, fieldnames=columns)
    writer.writeheader()
    for record in clean_records:
        writer.writerow({column: getattr(record, column) for column in columns})

    return Response(
        content=buffer.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="golden-master-{domain}.csv"'},
    )


def export_record_key(domain: str, record: object) -> str:
    if domain == "materials":
        return getattr(record, "material_number")
    if domain == "suppliers":
        return getattr(record, "supplier_number")
    if domain == "source-lists":
        return (
            f"{getattr(record, 'material_number') or 'MISSING'}|"
            f"{getattr(record, 'supplier_number') or 'MISSING'}|"
            f"{getattr(record, 'plant_code') or 'MISSING'}"
        )
    if domain == "boms":
        return (
            f"{getattr(record, 'parent_material_number') or 'MISSING'}>"
            f"{getattr(record, 'component_material_number') or 'MISSING'}@"
            f"{getattr(record, 'plant_code') or 'MISSING'}"
        )
    return ""
