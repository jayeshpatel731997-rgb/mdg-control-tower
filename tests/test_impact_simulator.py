from __future__ import annotations

from data.seeds.generate_seed_data import seed_database
from packages.impact_simulator import simulate_master_data_impact
from packages.rule_engine.engine import build_exception_model, run_validation


def test_impact_simulator_estimates_planning_exposure(db_session):
    seed_database(db_session, dirty=True)
    db_session.add_all([build_exception_model(result) for result in run_validation(db_session)])
    db_session.commit()

    summary = simulate_master_data_impact(db_session)

    assert summary.inventory_distortion_percent > 0
    assert summary.service_risk_exposure_percent > 0
    assert summary.planning_volatility_index > 0
    assert summary.estimated_stockout_risk_units > 0
