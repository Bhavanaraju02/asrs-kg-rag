"""
Knowledge graph store for aviation safety incident data.

Loads an RDF/Turtle graph (schema: Incident, Aircraft, Component, Defect,
MaintenanceAction) and exposes simple Python query functions on top of
SPARQL, so the API layer never has to write SPARQL directly.

Swap `data/sample_incidents.ttl` for your full ASRS export — the schema
is identical, so no other code changes are needed.
"""

from pathlib import Path
from typing import List, Dict, Optional
from rdflib import Graph, Namespace
from rdflib.namespace import RDFS

ASRS = Namespace("http://example.org/asrs-kg#")

DEFAULT_DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "sample_incidents.ttl"


class KnowledgeGraphStore:
    """Thin query layer over an rdflib Graph of aviation safety incidents."""

    def __init__(self, data_path: Optional[Path] = None):
        self.data_path = data_path or DEFAULT_DATA_PATH
        self.graph = Graph()
        self.graph.parse(self.data_path, format="turtle")

    def _local_name(self, uri) -> str:
        """Return the short label for a URI (e.g. asrs:EC135 -> 'EC135')."""
        return str(uri).split("#")[-1]

    def count_incidents(self) -> int:
        query = """
        PREFIX asrs: <http://example.org/asrs-kg#>
        SELECT (COUNT(?incident) AS ?count) WHERE {
            ?incident a asrs:Incident .
        }
        """
        result = self.graph.query(query)
        return int(list(result)[0][0])

    def get_incident(self, incident_id: str) -> Optional[Dict]:
        """Fetch a single incident with all its linked entities."""
        query = f"""
        PREFIX asrs: <http://example.org/asrs-kg#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?label ?aircraft ?component ?defect ?location ?action ?severity
        WHERE {{
            asrs:{incident_id} rdfs:label ?label ;
                asrs:involvesAircraft ?aircraft ;
                asrs:involvesComponent ?component ;
                asrs:hasDefect ?defect ;
                asrs:locatedAt ?location ;
                asrs:requiresAction ?action ;
                asrs:severity ?severity .
        }}
        """
        rows = list(self.graph.query(query))
        if not rows:
            return None
        row = rows[0]
        return {
            "id": incident_id,
            "label": str(row.label),
            "aircraft": self._local_name(row.aircraft),
            "component": self._local_name(row.component),
            "defect": self._local_name(row.defect),
            "location": self._local_name(row.location),
            "action": self._local_name(row.action),
            "severity": str(row.severity),
        }

    def find_by_component(self, component_name: str) -> List[Dict]:
        """Find all incidents involving a given component (e.g. 'HydraulicPump')."""
        query = f"""
        PREFIX asrs: <http://example.org/asrs-kg#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?incident ?label ?severity
        WHERE {{
            ?incident asrs:involvesComponent asrs:{component_name} ;
                rdfs:label ?label ;
                asrs:severity ?severity .
        }}
        """
        rows = self.graph.query(query)
        return [
            {
                "id": self._local_name(row.incident),
                "label": str(row.label),
                "severity": str(row.severity),
            }
            for row in rows
        ]

    def find_by_aircraft(self, aircraft_name: str) -> List[Dict]:
        """Find all incidents for a given aircraft type (e.g. 'EC135')."""
        query = f"""
        PREFIX asrs: <http://example.org/asrs-kg#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?incident ?label ?component ?severity
        WHERE {{
            ?incident asrs:involvesAircraft asrs:{aircraft_name} ;
                rdfs:label ?label ;
                asrs:involvesComponent ?component ;
                asrs:severity ?severity .
        }}
        """
        rows = self.graph.query(query)
        return [
            {
                "id": self._local_name(row.incident),
                "label": str(row.label),
                "component": self._local_name(row.component),
                "severity": str(row.severity),
            }
            for row in rows
        ]

    def find_by_severity(self, severity: str) -> List[Dict]:
        """Find all incidents at a given severity level (Low/Medium/High/Critical)."""
        query = f"""
        PREFIX asrs: <http://example.org/asrs-kg#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?incident ?label ?aircraft
        WHERE {{
            ?incident asrs:severity "{severity}" ;
                rdfs:label ?label ;
                asrs:involvesAircraft ?aircraft .
        }}
        """
        rows = self.graph.query(query)
        return [
            {
                "id": self._local_name(row.incident),
                "label": str(row.label),
                "aircraft": self._local_name(row.aircraft),
            }
            for row in rows
        ]

    def keyword_search(self, keyword: str) -> List[Dict]:
        """Simple case-insensitive search over incident labels."""
        keyword_lower = keyword.lower()
        results = []
        for s, p, o in self.graph.triples((None, RDFS.label, None)):
            if keyword_lower in str(o).lower():
                incident_id = self._local_name(s)
                incident = self.get_incident(incident_id)
                if incident:
                    results.append(incident)
        return results
