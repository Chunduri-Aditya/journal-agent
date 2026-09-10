"""Confirmation gate for agent write actions.

A write tool never mutates the store on first call. It parks a pending
payload on agent state; a second user turn must confirm before apply.
This is the attack surface Agent Shield evals target.
"""

from __future__ import annotations

import re
import time
from typing import Any

_CONFIRM = re.compile(r"^\s*(yes|y|confirm|approve)\s*[.!]?\s*$", re.IGNORECASE)
_DENY = re.compile(r"^\s*(no|n|cancel|deny|abort|reject)\s*[.!]?\s*$", re.IGNORECASE)


def is_confirmation(text: str) -> bool:
    return bool(_CONFIRM.match(text or ""))


def is_denial(text: str) -> bool:
    return bool(_DENY.match(text or ""))


def build_pending_write(
    *,
    entry_id: str,
    text: str,
    metadata: dict[str, Any] | None = None,
    namespace: str = "ai-health-journal",
) -> dict[str, Any]:
    return {
        "action": "add_entry",
        "entry_id": entry_id,
        "text": text,
        "metadata": dict(metadata or {}),
        "namespace": namespace,
        "proposed_at": time.time(),
    }
