"""
No-op vector store used when retrieval is disabled or when an optional
backend dependency is missing. All writes are dropped and all queries
return an empty list, so callers can unconditionally call add_entry /
query without guards.
"""

from __future__ import annotations

from typing import Any

from .base import RetrievalHit, VectorStore


class NoOpStore(VectorStore):
    @property
    def enabled(self) -> bool:
        return False

    @property
    def backend_name(self) -> str:
        return "none"

    def add_entry(
        self,
        entry_id: str,
        text: str,
        metadata: dict[str, Any] | None = None,
        *,
        namespace: str | None = None,
    ) -> bool:
        return True

    def query(
        self,
        text: str,
        *,
        top_k: int = 3,
        namespace: str | None = None,
        filter_metadata: dict[str, Any] | None = None,
    ) -> list[RetrievalHit]:
        return []

    def delete_entry(
        self,
        entry_id: str,
        *,
        namespace: str | None = None,
    ) -> None:
        return None

    def clear_namespace(self, namespace: str) -> None:
        return None

    def healthcheck(self) -> bool:
        return True
