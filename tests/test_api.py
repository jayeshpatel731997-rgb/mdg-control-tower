from __future__ import annotations


def test_api_seed_validate_and_list_exceptions(client):
    seed_response = client.post("/seed?dirty=true&reset=false")
    assert seed_response.status_code == 200
    assert seed_response.json()["mode"] == "dirty"

    validation_response = client.post("/validation/run")
    assert validation_response.status_code == 200
    exception_count = validation_response.json()["exceptions_created"]
    assert exception_count > 0

    exceptions_response = client.get("/exceptions")
    assert exceptions_response.status_code == 200
    assert len(exceptions_response.json()) == exception_count

    kpi_response = client.get("/kpis/data-quality-health")
    assert kpi_response.status_code == 200
    assert kpi_response.json()["total_exceptions"] == exception_count


def test_exception_workflow_status_update(client):
    client.post("/seed?dirty=true&reset=false")
    client.post("/validation/run")
    exception_id = client.get("/exceptions").json()[0]["id"]

    response = client.patch(
        f"/exceptions/{exception_id}/status",
        json={"status": "assigned", "owner": "Data Steward"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "assigned"
    assert payload["owner"] == "Data Steward"


def test_rule_catalog_endpoint(client):
    response = client.get("/rules")

    assert response.status_code == 200
    assert len(response.json()) >= 10


def test_impact_simulator_summary_endpoint(client):
    client.post("/seed?dirty=true&reset=false")
    client.post("/validation/run")

    response = client.get("/impact-simulator/summary")

    assert response.status_code == 200
    payload = response.json()
    assert payload["inventory_distortion_percent"] > 0
    assert payload["service_risk_exposure_percent"] > 0
    assert len(payload["drivers"]) == 5


def test_golden_master_export_endpoint(client):
    client.post("/seed?dirty=true&reset=false")
    client.post("/validation/run")

    response = client.get("/exports/golden-master/materials.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "material_number,description,material_type" in response.text
