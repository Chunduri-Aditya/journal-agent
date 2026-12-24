# Journal Agent

A journaling assistant, local models by default. One model call drafts a reply. By default a second checks it against what you wrote, and a third rewrites it when the check asks.

- **Crisis screen** (deterministic rules, no model): sensitivity 1.00 (27 of 27) and specificity 0.905 (38 of 42) on 69 synthetic cases. Six more cases are known misses and are not scored. The web app can reject an entry as off topic before these rules run.
- **Retrieval test:** Recall@3 0.855 (MiniLM) to 0.968 (nomic-embed-text) on 31 self written queries. This scores the embedder, not the app.

**Limits:** personal project for one user, not a medical tool. A failed check can let the draft through. The rewrite is not checked again. Hosted models are optional, tested with mock clients only, and receive your text.

```bash
./start.sh   # needs Ollama and Python 3.11 or 3.12; serves 127.0.0.1:5050
```

![Journal Agent web page](docs/ui-notebook.png)

*The web page with a sample entry.*

## What you get

- **Web page**: a quiet writing space with a Reflect button (`POST /analyze`).
- **FastAPI service**: `/v1/ingest`, `/v1/agent/invoke`, and `/v1/agent/stream`, which sends a status event, then the tool events and one final response after the turn is complete. An API key is required outside `ENV=dev` and `ENV=test`.
- **LangGraph agent**: routes to retrieval or a metadata lookup, and by default asks before it writes.
- **Draft, check, rewrite**: a second model call checks the draft against what you wrote, and a third rewrites it when the check asks for it. The rewrite is not checked again, two request modes of `/analyze` skip the check, and a failed check or rewrite can let the draft through.
- **Crisis rules**: deterministic and English only. In the default web mode they run after the draft, but an off topic gate runs first and can turn away a crisis entry worded as a short question. The two simpler request modes of `/analyze` skip them, and the agent runs them only when it drafts a reply. See [clinical design](docs/CLINICAL_DESIGN.md).
- **Retrieval over past entries**: optional. The settings template turns it on with Chroma. pgvector is another optional backend.
- **Evals**: retrieval, crisis rules and reframe quality. Results are in the [improvements log](docs/IMPROVEMENTS.md).

## Quickstart

Needs [Ollama](https://ollama.com) and Python 3.11 or 3.12, the versions in the CI file.

```bash
git clone https://github.com/Chunduri-Aditya/journal-agent.git
cd journal-agent
./start.sh                 # web app on http://127.0.0.1:5050
./start.sh --service       # FastAPI service on http://127.0.0.1:8080
./start.sh --check         # setup and checks only, does not start the app
```

`./start.sh` stops whatever already listens on the port, starts the app and runs one test entry. The web app exits when that test fails. The service test checks the start page, two status routes and that some answer comes back, not what it says, so read the printed answer. The service asks Ollama for `phi3:3.8b` and `samantha-mistral:7b`, which `./start.sh` does not pull. Run `ollama pull` for both first.

```bash
make setup                 # venv and core packages
make run                   # web app on 127.0.0.1:5000 unless FLASK_PORT is set
make service-install       # service and test packages
make verify                # compile, tests, crisis eval
```

## Configuration

Copy `.env.example` to `.env` (`./start.sh` does this on the first run). The template selects Ollama on this machine and a Chroma index on local disk:

```bash
LLM_BACKEND=ollama
ALLOW_CLOUD_LLM=false
VECTOR_BACKEND=chroma      # or none / pgvector / pinecone
ALLOW_CLOUD_VECTORSTORE=false
RETRIEVAL_ENABLED=true
```

The template also asks for the embedder nomic-embed-text. With Chroma, that needs the Python package `ollama`, which the install does not add yet. Without the package the app uses the MiniLM embedder of Chroma. With the package you must also run `ollama pull nomic-embed-text`, or retrieval finds nothing.

Hosted chat model (optional, example: Groq). Your journal text then leaves your machine. This path was tested with mock clients only, and the web app needs `pip install openai` inside `venv` first.

```bash
LLM_BACKEND=openai_compatible
ALLOW_CLOUD_LLM=true
OPENAI_COMPATIBLE_BASE_URL=https://api.groq.com/openai/v1
OPENAI_COMPATIBLE_API_KEY=gsk-...
```

Deploy checklist: [docs/DEPLOY.md](docs/DEPLOY.md). Trust boundary and cloud gates: [PRIVACY.md](PRIVACY.md).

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
| [PRIVACY.md](PRIVACY.md) | Trust boundary and cloud gates |

## License & disclaimer

MIT — see [LICENSE](LICENSE).

**This is not medical advice.** It is a personal journaling tool, not therapy or clinical care. If you need mental-health support, contact licensed professionals.

## History

On my resume this project is called AI Health Journal. This repo starts with one import commit, so the older steps are not in its history.

## How this was built

Built with AI coding agents as a supporting tool. The architecture, the thinking and the planning are mine.
