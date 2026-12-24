"""Safety package: crisis detection, tone policing, grounding checks, redaction."""

from __future__ import annotations

# Re-export redact from privacy
from ..privacy.redact import redact
from .crisis import (
    CRISIS_SUPPORT_MESSAGE,
    DISTRESS_STEADYING_MESSAGE,
    is_crisis,
    is_distress,
)
from .grounding import strip_ungrounded_quotes
from .tone import strip_harsh_text

__all__ = [
    "CRISIS_SUPPORT_MESSAGE",
    "DISTRESS_STEADYING_MESSAGE",
    "is_crisis",
    "is_distress",
    "redact",
    "strip_harsh_text",
    "strip_ungrounded_quotes",
]
