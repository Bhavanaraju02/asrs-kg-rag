"""
FastAPI service exposing an aviation safety knowledge graph for query.

Endpoints:
    GET /health                              -> liveness check
    GET /incidents/{incident_id}             -> single incident detail
    GET /incidents?component=X               -> filter by component
    GET /incidents?aircraft=X                -> filter by aircraft type
    GET /incidents?severity=X                -> filter by severity
    GET /search?q=keyword                    -> keyword search over incident labels
    GET /stats                               -> basic graph statistics
"""

from fastapi import FastAPI, HTTPException, Query
from typing import Optional
from src.kg.graph_store import KnowledgeGraphStore

app = FastAPI(
    title="Aviation Safety Knowledge Graph API",
    description="Query interface over an RDF knowledge graph of aviation safety incidents.",
    version="0.1.0",
)

kg = KnowledgeGraphStore()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/stats")
def stats():
    return {"total_incidents": kg.count_incidents()}


@app.get("/incidents/{incident_id}")
def get_incident(incident_id: str):
    incident = kg.get_incident(incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail=f"Incident '{incident_id}' not found")
    return incident


@app.get("/incidents")
def list_incidents(
    component: Optional[str] = Query(None, description="Filter by component, e.g. HydraulicPump"),
    aircraft: Optional[str] = Query(None, description="Filter by aircraft type, e.g. EC135"),
    severity: Optional[str] = Query(None, description="Filter by severity: Low, Medium, High, Critical"),
):
    if component:
        return kg.find_by_component(component)
    if aircraft:
        return kg.find_by_aircraft(aircraft)
    if severity:
        return kg.find_by_severity(severity)
    raise HTTPException(
        status_code=400,
        detail="Provide one of: component, aircraft, severity",
    )


@app.get("/search")
def search(q: str = Query(..., min_length=2, description="Keyword to search incident labels")):
    return kg.keyword_search(q)
