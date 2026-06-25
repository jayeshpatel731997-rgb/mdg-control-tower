from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import delete
from sqlalchemy.orm import Session

from apps.api.app.models import BOM, Material, Plant, Supplier, SupplierMaterial, ValidationException


TODAY = date.today()
STALE_DATE = TODAY - timedelta(days=540)
CURRENT_DATE = TODAY - timedelta(days=30)


def build_seed_data(dirty: bool = True) -> dict[str, list[object]]:
    materials = [
        Material(
            material_number="FG-1000",
            description="Finished pump assembly",
            material_type="finished_good",
            base_uom="EA",
            status="active",
            planner_owner="Avery Chen",
            safety_stock=120,
            standard_cost=450.0,
            last_reviewed_at=CURRENT_DATE,
        ),
        Material(
            material_number="RM-2000",
            description="Precision casting",
            material_type="raw_material",
            base_uom="EA",
            status="active",
            planner_owner="Jordan Lee",
            safety_stock=300,
            standard_cost=42.5,
            last_reviewed_at=CURRENT_DATE,
        ),
        Material(
            material_number="RM-2100",
            description="Control board",
            material_type="raw_material",
            base_uom="EA",
            status="active",
            planner_owner="Morgan Diaz",
            safety_stock=180,
            standard_cost=88.0,
            last_reviewed_at=CURRENT_DATE,
        ),
        Material(
            material_number="PK-3000",
            description="Export packaging kit",
            material_type="packaging",
            base_uom="EA",
            status="active",
            planner_owner="Sam Rivera",
            safety_stock=500,
            standard_cost=6.75,
            last_reviewed_at=CURRENT_DATE,
        ),
    ]

    suppliers = [
        Supplier(
            supplier_number="SUP-100",
            name="Northstar Components",
            country="US",
            status="active",
            quality_rating=96.5,
            last_reviewed_at=CURRENT_DATE,
        ),
        Supplier(
            supplier_number="SUP-200",
            name="Atlas Industrial Supply",
            country="MX",
            status="active",
            quality_rating=93.2,
            last_reviewed_at=CURRENT_DATE,
        ),
        Supplier(
            supplier_number="SUP-300",
            name="Pacific Electronics",
            country="TW",
            status="active",
            quality_rating=91.1,
            last_reviewed_at=CURRENT_DATE,
        ),
    ]

    plants = [
        Plant(
            plant_code="DAL",
            name="Dallas Assembly",
            region="North America",
            timezone="America/Chicago",
            status="active",
            last_reviewed_at=CURRENT_DATE,
        ),
        Plant(
            plant_code="MEX",
            name="Monterrey Components",
            region="North America",
            timezone="America/Monterrey",
            status="active",
            last_reviewed_at=CURRENT_DATE,
        ),
    ]

    supplier_materials = [
        SupplierMaterial(
            material_number="RM-2000",
            supplier_number="SUP-100",
            plant_code="DAL",
            approved_source=True,
            lead_time_days=18,
            moq=100,
            lot_size=100,
            status="active",
            owner="Jordan Lee",
            valid_until=TODAY + timedelta(days=180),
            last_reviewed_at=CURRENT_DATE,
        ),
        SupplierMaterial(
            material_number="RM-2100",
            supplier_number="SUP-300",
            plant_code="DAL",
            approved_source=True,
            lead_time_days=35,
            moq=50,
            lot_size=50,
            status="active",
            owner="Morgan Diaz",
            valid_until=TODAY + timedelta(days=180),
            last_reviewed_at=CURRENT_DATE,
        ),
        SupplierMaterial(
            material_number="PK-3000",
            supplier_number="SUP-200",
            plant_code="MEX",
            approved_source=True,
            lead_time_days=7,
            moq=500,
            lot_size=500,
            status="active",
            owner="Sam Rivera",
            valid_until=TODAY + timedelta(days=180),
            last_reviewed_at=CURRENT_DATE,
        ),
    ]

    boms = [
        BOM(
            parent_material_number="FG-1000",
            component_material_number="RM-2000",
            plant_code="DAL",
            quantity_per=1,
            scrap_percent=2,
            status="active",
            valid_from=TODAY - timedelta(days=120),
            valid_until=TODAY + timedelta(days=365),
        ),
        BOM(
            parent_material_number="FG-1000",
            component_material_number="RM-2100",
            plant_code="DAL",
            quantity_per=1,
            scrap_percent=1,
            status="active",
            valid_from=TODAY - timedelta(days=120),
            valid_until=TODAY + timedelta(days=365),
        ),
        BOM(
            parent_material_number="FG-1000",
            component_material_number="PK-3000",
            plant_code="DAL",
            quantity_per=1,
            scrap_percent=0,
            status="active",
            valid_from=TODAY - timedelta(days=120),
            valid_until=TODAY + timedelta(days=365),
        ),
    ]

    if dirty:
        materials.extend(
            [
                Material(
                    material_number="RM-2100",
                    description="Control board duplicate",
                    material_type="raw_material",
                    base_uom="EA",
                    status="active",
                    planner_owner="Morgan Diaz",
                    safety_stock=180,
                    standard_cost=88.0,
                    last_reviewed_at=CURRENT_DATE,
                ),
                Material(
                    material_number="RM-2200",
                    description=None,
                    material_type="raw_material",
                    base_uom=None,
                    status="active",
                    planner_owner=None,
                    safety_stock=-20,
                    standard_cost=12.0,
                    last_reviewed_at=STALE_DATE,
                ),
            ]
        )
        suppliers.extend(
            [
                Supplier(
                    supplier_number="SUP-300",
                    name="Pacific Electronics Duplicate",
                    country="TW",
                    status="active",
                    quality_rating=91.1,
                    last_reviewed_at=CURRENT_DATE,
                ),
                Supplier(
                    supplier_number="SUP-400",
                    name=None,
                    country=None,
                    status="inactive",
                    quality_rating=None,
                    last_reviewed_at=STALE_DATE,
                ),
            ]
        )
        supplier_materials.extend(
            [
                SupplierMaterial(
                    material_number="RM-2200",
                    supplier_number="SUP-404",
                    plant_code="DAL",
                    approved_source=True,
                    lead_time_days=-5,
                    moq=0,
                    lot_size=10,
                    status="active",
                    owner=None,
                    valid_until=TODAY - timedelta(days=1),
                    last_reviewed_at=STALE_DATE,
                ),
                SupplierMaterial(
                    material_number="RM-2300",
                    supplier_number="SUP-100",
                    plant_code="XXX",
                    approved_source=False,
                    lead_time_days=420,
                    moq=250,
                    lot_size=100,
                    status="active",
                    owner="Avery Chen",
                    valid_until=TODAY + timedelta(days=30),
                    last_reviewed_at=CURRENT_DATE,
                ),
            ]
        )
        boms.extend(
            [
                BOM(
                    parent_material_number="FG-1000",
                    component_material_number="RM-9999",
                    plant_code="DAL",
                    quantity_per=2,
                    scrap_percent=5,
                    status="active",
                    valid_from=TODAY - timedelta(days=10),
                    valid_until=TODAY + timedelta(days=180),
                ),
                BOM(
                    parent_material_number="RM-2000",
                    component_material_number="RM-2000",
                    plant_code="DAL",
                    quantity_per=0,
                    scrap_percent=125,
                    status="active",
                    valid_from=TODAY - timedelta(days=10),
                    valid_until=TODAY + timedelta(days=180),
                ),
            ]
        )

    return {
        "materials": materials,
        "suppliers": suppliers,
        "plants": plants,
        "supplier_materials": supplier_materials,
        "boms": boms,
    }


def seed_database(db: Session, dirty: bool = True) -> dict[str, int]:
    for model in (ValidationException, BOM, SupplierMaterial, Plant, Supplier, Material):
        db.execute(delete(model))
    seed_data = build_seed_data(dirty=dirty)
    for records in seed_data.values():
        db.add_all(records)
    db.commit()
    return {name: len(records) for name, records in seed_data.items()}

