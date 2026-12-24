# Journal Agent — Agentic RAG Service

**Product surface** for this repository: the FastAPI and LangGraph service, with pgvector as an optional backend.
The Flask UI (`./start.sh`) is a **local lab / reference** for journaling experiments. It is not the service described here.

## Deployment posture (single-tenant)

- One owner behind one shared `JOURNAL_AGENT_API_KEY`. Outside `ENV=dev`, the key is **required** (fail-closed).
- `namespace` is server/config-derived for normal clients (not a multi-tenant identity boundary).
- `session_id` must be supplied by the client; there is no shared `"default"` session.
- Not a multi-user SaaS. There is no tenant isolation beyond the single-owner model.

## Evidence map

| Part | Primary files | Tests |
|------|---------------|-------|
| LangGraph + gated write | `agent/graph.py`, `agent/tools.py`, `agent/confirmation.py` | `tests/test_agent_routing.py` |
| pgvector path | `vector_store/pgvector_store.py`, `chunking.py`, `embedders.py`, `config.py` | `tests/test_chunking.py`, `tests/test_embedders.py` |
| FastAPI service | `service/main.py` | `tests/test_service_health.py`, `tests/test_service_agent.py` |
| Provider + Docker | `providers/`, `Dockerfile.service`, `docker-compose.yml` | provider unit tests (existing) |
| Write regression | `agent/tools.py` (`retrieval_disabled`) | `tests/test_service_agent.py::test_confirm_on_noop_does_not_claim_applied` |

## Not done yet

| Item | What is missing |
|------|-----------------|
| Public cloud URL / live traffic | `fly deploy` + external `GET /readyz` 200 |
| Recall@k across three chunk sizes | run `scripts/chunk_sweep.py` and record numbers |
| Langfuse latency finding | enable keys (with text scrubbing) and read real traces |
| CI blocks merges on live ASR | set `JOURNAL_AGENT_URL` and enforce branch protection |

## Flask lab (not product)

Treat as local-only reference code:

- Crisis / tone / grounding floors historically lived in `app.py`; the service path shares them via `safety/` when wired.
- Session cookie history and `/transcribe` are lab features, not part of the service.
- Flask Dockerfile is not the supported deploy path; use `Dockerfile.service`.


## Dependency notes

- `chromadb` may still show `pip-audit` advisories without a fixed release; CI reports them with `continue-on-error` until upstream ships a fix.
## Deploy

See [DEPLOY.md](DEPLOY.md) for Fly.io + Neon + Groq (free OSS) / Anthropic (paid).

## Run

```bash
./start.sh --service          # FastAPI on :8080
./start.sh                    # Flask UI on :5050
make service-test             # agent/service regression suite
docker compose up --build     # local Postgres+pgvector + API
```

## Architecture

```
Client → FastAPI (service/main.py)
           ├─ /healthz, /readyz
           ├─ /v1/ingest          → chunk → embed → pgvector
           └─ /v1/agent/*         → LangGraph
                                      ├─ retrieve_journal
                                      ├─ query_entry_metadata
                                      └─ propose_write → confirm_gate → apply
           └─ Langfuse spans (optional)
```

Internal RAG namespace default remains `ai-health-journal` (storage key, not product name).
