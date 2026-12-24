# Privacy and the trust boundary

This project turns journal history into a locally stored RAG index. The design
goal: **send no journal content to another host** unless you open a cloud gate.
This document states how far that holds, and where it does not.

## Trust boundary

The trust boundary is **local disk**. With the settings in `.env.example`, journal
text, its embeddings and the index are stored on local disk, and the model calls go
to Ollama on this machine. Other settings send entry text to hosted services. The
Fly.io configuration in this repo (`fly.toml`) does: it sets a hosted chat model and
hosted embeddings.

## Data flow (default config)

```
journal entry
  -> Flask /analyze (in-process, localhost)
  -> Ollama at localhost:11434            (analysis; local inference)
  -> local embedder (nomic-embed-text via Ollama, or ONNX MiniLM)  (embeddings; no network)
  -> Chroma PersistentClient ./storage/chroma  (index; local disk)
```

Retrieval reverses the last two steps: the current entry is embedded locally and
matched against the local Chroma collection for the session namespace.

## The three leak points, and how each is closed

A RAG journal can leak content in three independent places. "Local vector DB" is
not enough on its own.

| Layer | Default | Content leaves host? | Gate |
|---|---|---|---|
| Vector DB | Chroma, `./storage/chroma`, telemetry off | No | `VECTOR_BACKEND=chroma`, `ALLOW_CLOUD_VECTORSTORE=false` |
| Embeddings | Chroma built-in ONNX MiniLM, or `nomic-embed-text` through Ollama | No | `EMBEDDING_BACKEND=default` or `ollama` |
| LLM inference | Ollama `localhost:11434` | No | `LLM_BACKEND=ollama`, `ALLOW_CLOUD_LLM=false` |
| Transcription | local Whisper | No | optional dependency, runs on-host |

Cloud paths exist but are gated shut by default:

- **Pinecone** (cloud vector DB): requires `ALLOW_CLOUD_VECTORSTORE=true`. If
  enabled, entry vectors and text are stored off-host. Embeddings are still
  computed locally (SentenceTransformer MiniLM).
- **Anthropic** (cloud LLM): double-gated. Requires `LLM_BACKEND=anthropic`
  **and** `ALLOW_CLOUD_LLM=true`. The Anthropic client is never constructed and
  `ANTHROPIC_API_KEY` is never read into memory while the gate is closed
  (`providers/factory.py`). If enabled, raw entry text is sent to Anthropic.
- **OpenAI compatible hosts** (cloud LLM, for example Groq): requires
  `LLM_BACKEND=openai_compatible` **and** `ALLOW_CLOUD_LLM=true`. If enabled, raw
  entry text is sent to that host.
- **OpenAI embeddings** (used with pgvector): requires `EMBEDDING_BACKEND=openai`
  **and** `ALLOW_CLOUD_VECTORSTORE=true`. If enabled, raw entry text is sent to
  OpenAI.
- **Postgres on another host** (pgvector): requires `ALLOW_CLOUD_VECTORSTORE=true`.
  If enabled, entry vectors and text are stored there.
- **Langfuse** (tracing in the service): requires `LANGFUSE_ENABLED=true` and its
  keys. If enabled, trace data is sent to the Langfuse host. The `text`, `context`
  and `pending_write` fields are replaced first, unless `TRACE_INCLUDE_TEXT=true`. Your message to the agent (`query`) and the short previews of stored entries (`preview`) are not replaced, so journal text can still leave the machine.

## At rest

- Entries are stored in the local Chroma DB. Under `PRIVACY_MODE=strict`, emails
  and phone numbers are scrubbed (`privacy/redact.py`) before an entry is
  persisted, so the retrievable history and its metadata carry no such PII. Mode
  change is not retroactive: entries written under a looser mode keep their text.
- `PRIVACY_MODE=balanced` (default) stores raw entry text locally. This is the
  historical behavior; local disk is the trust boundary either way.
- `chat_history.json` (raw source chats) and the Chroma DB are gitignored and
  never committed.

## What "private" guarantees — and what it does not

With the settings in `.env.example` the app is designed to:

- Send entry text only to Ollama on this machine. The Fly.io configuration in this
  repo uses hosted models, and there the text leaves the machine.
- Send no third-party telemetry from the vector store (`anonymized_telemetry=False`).

Does **not** guarantee:

- Encryption at rest. The local DB is plaintext on disk; rely on full-disk
  encryption for that layer.
- Redaction unless `PRIVACY_MODE=strict`. Balanced mode stores raw text locally.
- Offline-on-first-run: model weights (Chroma embedder ~80MB, Whisper) download
  once from a public CDN. Pre-cache them for a fully air-gapped run. These are
  model weights inbound, never journal data outbound.

## The reference corpus and other calls to outside hosts

`scripts/ingest_reference_corpus.py` (a manual, one-time admin script, not part
of the running app's request path) fetches OpenStax *Psychology 2e* pages from
`openstax.org` over HTTPS:

- **Inbound only.** The script downloads public textbook pages; it never sends
  journal content, entries, or anything else about the user to `openstax.org`.
- **Off by default, and gated separately from the fetch.**
  `REFERENCE_CORPUS_ENABLED=false` by default controls whether `/analyze` *uses*
  the corpus. The fetch itself only happens when the script is run by hand.
- **Cached and gitignored.** Fetched pages are cached in
  `.runtime/reference_corpus/` so re-running the script doesn't re-hit the
  network, and that directory, like the resulting Chroma collection, is never
  committed (see `docs/CLINICAL_DESIGN.md` §7 for the license terms this
  enforces).

Other parts of this repository can also reach other hosts. The web page loads a font
from Google. The hosted model, embedding, database, Pinecone and Langfuse paths send
data when you turn them on. One eval (`evals/valence_external_validation.py`)
downloads a public dataset.

## How to verify

- Retrieval path, live: `make verify-rag` (`scripts/verify_rag.py`) proves real
  semantic match, namespace isolation, and self-exclusion against live Chroma.
- Gates: confirm `.env` has `ALLOW_CLOUD_VECTORSTORE=false`, `LLM_BACKEND=ollama`,
  `ALLOW_CLOUD_LLM=false`.
- At-rest redaction: `pytest tests/test_privacy_redaction.py`.
