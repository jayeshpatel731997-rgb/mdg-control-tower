from __future__ import annotations

from data.seeds.generate_seed_data import build_seed_data, seed_database


def test_dirty_seed_data_contains_intentional_quality_issues(db_session):
    seed_data = build_seed_data(dirty=True)

    material_numbers = [record.material_number for record in seed_data["materials"]]
    assert material_numbers.count("RM-2100") == 2
    assert any(record.lead_time_days and record.lead_time_days < 0 for record in seed_data["supplier_materials"])
    assert any(record.component_material_number == "RM-9999" for record in seed_data["boms"])

    counts = seed_database(db_session, dirty=True)
    assert counts["materials"] == 6
    assert counts["supplier_materials"] == 5


def test_clean_seed_data_has_core_domain_records(db_session):
    counts = seed_database(db_session, dirty=False)

    assert counts == {
        "materials": 4,
        "suppliers": 3,
        "plants": 2,
        "supplier_materials": 3,
        "boms": 3,
    }

