# Aviation Safety Knowledge Graph API

A REST API over an RDF knowledge graph of aviation safety incidents, built with **FastAPI** and **rdflib**, with full **CI/CD** (GitHub Actions), **containerized deployment** (Docker), and a test suite.

This is a portfolio implementation of a knowledge-graph query service, in the same schema style as production aircraft-maintenance KG work (Component / Defect / MaintenanceAction / Location), built on a small public-style sample dataset.

## Architecture

```
Client
  │
  ▼
FastAPI (src/api/main.py)  ──►  KnowledgeGraphStore (src/kg/graph_store.py)
                                        │
                                        ▼
                                 rdflib Graph  ◄── data/sample_incidents.ttl (RDF/Turtle)
```

- **Knowledge graph layer**: RDF triples loaded via `rdflib`, queried with SPARQL under the hood, exposed as plain Python functions.
- **API layer**: FastAPI, with typed query parameters and JSON responses.
- **Data**: `.ttl` (Turtle) format — swap in a larger export by replacing `data/sample_incidents.ttl` with no code changes required, as long as the schema (predicates) matches.

## Schema

| Entity | Example |
|---|---|
| `Incident` | `asrs:incident_001` |
| `Aircraft` | `EC135`, `AS350`, `Bell407` |
| `Component` | `HydraulicPump`, `TailRotorBlade`, `MainRotorBlade` |
| `Defect` | `PressureLoss`, `ExcessiveVibration`, `StructuralCrack` |
| `MaintenanceAction` | `InspectSeals`, `BalanceCheck`, `ReplaceBlade` |

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Liveness check |
| GET | `/stats` | Total incident count |
| GET | `/incidents/{id}` | Full detail for one incident |
| GET | `/incidents?aircraft=EC135` | Filter by aircraft type |
| GET | `/incidents?component=HydraulicPump` | Filter by component |
| GET | `/incidents?severity=Critical` | Filter by severity |
| GET | `/search?q=vibration` | Keyword search over incident labels |

Interactive docs available at `/docs` once running (FastAPI's built-in Swagger UI).

## Running locally

```bash
pip install -r requirements.txt
uvicorn src.api.main:app --reload
```

Then visit `http://localhost:8000/docs`.

## Running with Docker

```bash
docker compose up --build
```

## Running tests

```bash
python -m pytest tests/ -v
```

16 tests covering the knowledge graph query layer and the API endpoints (success paths, 404s, filters, keyword search).

## CI/CD

Every push to `main` triggers a GitHub Actions workflow (`.github/workflows/ci.yml`) that:
1. Installs dependencies
2. Lints with `flake8`
3. Runs the full pytest suite
4. Builds the Docker image

See the **Actions** tab for pipeline history.

## Roadmap

- [ ] Multi-agent query layer (LangGraph): query classifier → KG retriever → answer synthesizer
- [ ] Deploy to AWS EC2 (Free Tier)
- [ ] Prometheus + Grafana monitoring
- [ ] Kubernetes deployment (Minikube)

## Tech stack

`Python` · `FastAPI` · `rdflib` (RDF/SPARQL) · `pytest` · `Docker` · `GitHub Actions`
