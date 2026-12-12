import pytest
from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["graph_loaded"] is True


def test_network_endpoint_reports_supported_bounds():
    response = client.get("/network")
    assert response.status_code == 200
    bounds = response.json()["bounds"]
    assert bounds["south"] < bounds["north"]
    assert bounds["west"] < bounds["east"]


def test_known_route_success():
    response = client.post("/route", json={
        "source_lat": 17.4948,
        "source_lon": 78.3996,
        "destination_lat": 17.4840,
        "destination_lon": 78.3900,
        "algorithm": "dijkstra",
        "traffic": "medium",
        "optimization": "distance",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["distance_km"] == 3.156
    assert data["path_nodes"] > 1


def test_compare_dijkstra_astar_same_distance():
    response = client.post("/compare", json={
        "source_lat": 17.4948,
        "source_lon": 78.3996,
        "destination_lat": 17.4840,
        "destination_lon": 78.3900,
        "benchmark_runs": 3,
        "traffic": "medium",
        "optimization": "distance",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["dijkstra"]["distance_km"] == data["astar"]["distance_km"]
    assert data["dijkstra"]["median_execution_time_ms"] >= 0


def test_unsupported_location_error():
    response = client.post("/route", json={
        "source_lat": 17.3616,
        "source_lon": 78.4746,
        "destination_lat": 17.4840,
        "destination_lon": 78.3900,
        "algorithm": "dijkstra",
    })
    assert response.status_code == 400
    assert "supported area" in response.json()["detail"]
