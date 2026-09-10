from __future__ import annotations

import logging

from ..config import load_config
from .base import VectorStore
from .chunking import ChunkingConfig
from .noop_store import NoOpStore

logger = logging.getLogger(__name__)


def get_vector_store(
    default_namespace: str | None = None,
) -> VectorStore:
    """
    Return a concrete VectorStore based on config.

    Behavior:
      - If `RETRIEVAL_ENABLED=false`, returns NoOpStore regardless of backend.
      - Else, `VECTOR_BACKEND`:
          - `none`     -> NoOpStore
          - `chroma`   -> ChromaStore (requires chromadb)
          - `pgvector` -> PgVectorStore (Postgres + pgvector; cloud gated)
          - `pinecone` -> PineconeStore (requires optional deps + cloud opt-in)
          - anything else -> logs a warning and returns NoOpStore

    `default_namespace` is a fallback used when a caller doesn't pass
    a per-call `namespace=` kwarg. It does not fix the namespace — each
    call may still supply its own.
    """
    cfg = load_config()
    ns = default_namespace or cfg.rag_namespace_fixed

    if not cfg.retrieval_enabled:
        logger.info("Retrieval disabled (RETRIEVAL_ENABLED=false).")
        return NoOpStore()

    backend = (cfg.vector_backend or "none").lower()

    if backend == "none":
        logger.info("Vector backend disabled (VECTOR_BACKEND=none).")
        return NoOpStore()

    if backend == "chroma":
        try:
            from .chroma_store import ChromaStore
        except ImportError as e:
            logger.error(f"Chroma selected but unavailable; using noop. {e}")
            return NoOpStore()
        try:
            from .embeddings import build_embedding_function

            logger.info(f"Using Chroma vector backend (default namespace={ns}).")
            return ChromaStore(
                default_namespace=ns,
                embedding_function=build_embedding_function(cfg),
            )
        except RuntimeError as e:
            logger.error(f"Chroma init failed; using noop. {e}")
            return NoOpStore()

    if backend == "pgvector":
        try:
            from .embedders import build_embedder
            from .pgvector_store import PgVectorStore
        except ImportError as e:
            raise RuntimeError(f"pgvector backend unavailable: {e}") from e
        logger.info(f"Using pgvector backend (default namespace={ns}).")
        return PgVectorStore(
            database_url=cfg.database_url or None,
            embedder=build_embedder(cfg),
            chunking=ChunkingConfig(
                chunk_size=cfg.chunk_size,
                chunk_overlap=cfg.chunk_overlap,
            ),
            default_namespace=ns,
            hnsw_m=cfg.hnsw_m,
            hnsw_ef_construction=cfg.hnsw_ef_construction,
            hnsw_ef_search=cfg.hnsw_ef_search,
            allow_cloud=cfg.allow_cloud_vectorstore,
        )

    if backend == "pinecone":
        if not cfg.allow_cloud_vectorstore:
            raise RuntimeError(
                "cloud_vectorstore_not_enabled: set ALLOW_CLOUD_VECTORSTORE=true "
                "to enable Pinecone."
            )
        try:
            from .pinecone_store import PineconeStore
        except ImportError as e:
            raise RuntimeError(f"Pinecone backend unavailable: {e}") from e
        logger.info(f"Using Pinecone vector backend (default namespace={ns}).")
        return PineconeStore(default_namespace=ns)

    logger.warning(f"Unknown VECTOR_BACKEND={backend!r}; using noop.")
    return NoOpStore()
