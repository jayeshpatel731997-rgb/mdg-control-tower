from __future__ import annotations

from data.seeds.generate_seed_data import seed_database
from packages.rule_engine.engine import run_validation


def test_dirty_data_creates_expected_validation_failures(db_session):
    seed_database(db_session, dirty=True)

    results = run_validation(db_session)
    rule_codes = {result.rule_code for result in results}

    assert "MAT-DUP-001" in rule_codes
    assert "SUP-DUP-001" in rule_codes
    assert "SRC-REF-001" in rule_codes
    assert "SRC-LT-001" in rule_codes
    assert "SRC-MOQ-001" in rule_codes
    assert "BOM-REF-001" in rule_codes
    assert "BOM-CONSIST-001" in rule_codes
    assert "STALE-001" in rule_codes
    assert any(result.severity == "critical" for result in results)


def test_clean_data_has_no_validation_failures(db_session):
    seed_database(db_session, dirty=False)

    results = run_validation(db_session)

    assert results == []

