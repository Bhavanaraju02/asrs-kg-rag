import pytest
from src.kg.graph_store import KnowledgeGraphStore


@pytest.fixture(scope="module")
def kg():
    return KnowledgeGraphStore()


def test_count_incidents(kg):
    assert kg.count_incidents() == 8


def test_get_incident_returns_expected_fields(kg):
    incident = kg.get_incident("incident_001")
    assert incident is not None
    assert incident["aircraft"] == "EC135"
    assert incident["component"] == "HydraulicPump"
    assert incident["severity"] == "Medium"


def test_get_incident_not_found_returns_none(kg):
    assert kg.get_incident("incident_999") is None


def test_find_by_component(kg):
    results = kg.find_by_component("HydraulicPump")
    assert len(results) == 1
    assert results[0]["id"] == "incident_001"


def test_find_by_aircraft(kg):
    results = kg.find_by_aircraft("EC135")
    ids = {r["id"] for r in results}
    assert "incident_001" in ids
    assert "incident_002" in ids
    assert len(results) == 4


def test_find_by_severity_critical(kg):
    results = kg.find_by_severity("Critical")
    assert len(results) == 1
    assert results[0]["id"] == "incident_005"


def test_keyword_search_matches_label_substring(kg):
    results = kg.keyword_search("vibration")
    ids = {r["id"] for r in results}
    assert "incident_002" in ids


def test_keyword_search_no_match_returns_empty(kg):
    results = kg.keyword_search("nonexistent_keyword_xyz")
    assert results == []
