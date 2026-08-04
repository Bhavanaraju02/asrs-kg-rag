from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_stats():
    response = client.get("/stats")
    assert response.status_code == 200
    assert response.json()["total_incidents"] == 8


def test_get_incident_success():
    response = client.get("/incidents/incident_005")
    assert response.status_code == 200
    body = response.json()
    assert body["severity"] == "Critical"
    assert body["aircraft"] == "EC135"


def test_get_incident_not_found():
    response = client.get("/incidents/incident_999")
    assert response.status_code == 404


def test_list_incidents_by_aircraft():
    response = client.get("/incidents", params={"aircraft": "EC135"})
    assert response.status_code == 200
    assert len(response.json()) == 4


def test_list_incidents_by_component():
    response = client.get("/incidents", params={"component": "HydraulicPump"})
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_list_incidents_no_filter_returns_400():
    response = client.get("/incidents")
    assert response.status_code == 400


def test_search_keyword():
    response = client.get("/search", params={"q": "crack"})
    assert response.status_code == 200
    results = response.json()
    assert any(r["id"] == "incident_005" for r in results)
