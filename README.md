# Journal Agent

Privacy-first journaling assistant with **agentic RAG**: LangGraph tools, pgvector/Chroma retrieval, a FastAPI service, and a local Flask notebook UI. LLMs stay on **Ollama** by default; Anthropic and OpenAI-compatible hosts (e.g. Groq) are opt-in behind explicit gates.

![Journal Agent notebook UI](docs/ui-notebook.png)

*Flask lab UI (`:5050`): writing sheet, recent entries, Reflection after Draft → Verify → Refine.*

## What you get

- **Flask notebook UI** — quiet writing space + Reflect (`POST /analyze`)
- **FastAPI Journal Agent** — `/v1/ingest`, `/v1/agent/invoke`, streaming, API-key gate outside `ENV=dev`
- **LangGraph agent** — retrieve / metadata / confirmation-gated writes
- **Quality pipeline** — Draft → Verify → Revise with grounding checks
- **Safety floor** — deterministic crisis / distress handling (see [clinical design](docs/CLINICAL_DESIGN.md))
- **Measured evals** — retrieval, crisis, reframe (see [improvements log](docs/IMPROVEMENTS.md))

## Quickstart

```bash
git clone https://github.com/Chunduri-Aditya/journal-agent.git
cd journal-agent
./start.sh                 # install + Ollama check + Reflect smoke → http://127.0.0.1:5050
./start.sh --service       # FastAPI product → http://127.0.0.1:8080
./start.sh --check         # preflight only
```

`./start.sh` frees the listen port, boots the app, and **fails closed** if startup smoke (`POST /analyze` or the service smoke) does not pass — so a bad cloud API key cannot leave Reflect looking “broken.”

```bash
make setup                 # venv + core deps
make run                   # python -m src.app
make verify                # compile + tests + crisis eval
```

## Configuration

Copy `.env.example` → `.env` (done automatically by `./start.sh` on first run). Defaults are local-only:

```bash
LLM_BACKEND=ollama
ALLOW_CLOUD_LLM=false
VECTOR_BACKEND=chroma      # or none / pgvector / pinecone
ALLOW_CLOUD_VECTORSTORE=false
RETRIEVAL_ENABLED=true
```

Cloud chat (example: Groq):

```bash
LLM_BACKEND=openai_compatible
ALLOW_CLOUD_LLM=true
OPENAI_COMPATIBLE_BASE_URL=https://api.groq.com/openai/v1
OPENAI_COMPATIBLE_API_KEY=gsk-...
```

Deploy checklist: [docs/DEPLOY.md](docs/DEPLOY.md). Privacy posture: [PRIVACY.md](PRIVACY.md).

## Layout

```
src/
  app.py              # Flask lab UI
  service/main.py     # FastAPI Journal Agent
  agent/              # LangGraph graph + tools
  providers/          # Ollama / Anthropic / OpenAI-compatible
  vector_store/       # chroma / pgvector / pinecone / noop
  safety/             # crisis floor, tone, grounding
  web/                # templates + static
evals/                # offline + live evaluation
scripts/              # smoke_flask, smoke_service, …
start.sh              # one-shot launcher + startup smoke
```

Path map after the `src/` move: [FILE_MAPPING.md](FILE_MAPPING.md).

## Docs

| Doc | Purpose |
|-----|---------|
| [docs/JOURNAL_AGENT.md](docs/JOURNAL_AGENT.md) | Product surface / agent API |
| [docs/DEPLOY.md](docs/DEPLOY.md) | Fly / Groq / pgvector deploy |
| [docs/CLINICAL_DESIGN.md](docs/CLINICAL_DESIGN.md) | Safety & clinical framing |
| [docs/IMPROVEMENTS.md](docs/IMPROVEMENTS.md) | Measured retrieval / reframe results |
| [PRIVACY.md](PRIVACY.md) | Local-first + cloud gates |
| [docs/upgrades/README.md](docs/upgrades/README.md) | Upgrade roadmap |

## License & disclaimer

MIT — see [LICENSE](LICENSE).

**This is not medical advice.** It is a personal journaling tool, not therapy or clinical care. If you need mental-health support, contact licensed professionals.
