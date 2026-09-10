from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class GroundingSource(BaseModel):
    """One retrieved source referenced in an analysis."""

    model_config = ConfigDict(extra="forbid")

    id: str | None = None
    score: float = 0.0
    ts: str | None = None
    preview: str


class AnalysisOutput(BaseModel):
    """
    Structured analysis produced by the draft/revise stages.

    Required fields match DRAFT_JSON_SCHEMA in llm_client.py. The grounding_*
    and uncertainties fields are optional enrichment emitted by the LangChain
    insight chain; they default to empty and do not need to be present in
    Ollama responses to pass validation.

    extra="forbid" guards against models hallucinating additional keys.
    """

    model_config = ConfigDict(extra="forbid")

    summary: str = Field(min_length=1)
    emotions: list[str] = Field(default_factory=list)
    patterns: list[str] = Field(default_factory=list)
    triggers: list[str] = Field(default_factory=list)
    coping_suggestions: list[str] = Field(default_factory=list, max_length=10)
    quotes_from_user: list[str] = Field(default_factory=list, max_length=5)
    confidence: float = Field(ge=0.0, le=1.0)

    # Coaching on *how* to journal, and a compassionate reframe of a negative
    # thought pattern. reframe is "" for neutral/positive entries and is force-
    # cleared by the crisis gate (see app._apply_reframe_gate) on crisis entries.
    journaling_feedback: list[str] = Field(default_factory=list, max_length=5)
    reframe: str = ""

    # Set deterministically by the crisis gate, never by the model. A crisis
    # entry suppresses `reframe` and routes to support instead of positivity.
    crisis_support: bool = False
    support_message: str = ""

    # Set deterministically by the distress gate (app._apply_reframe_gate), never
    # by the model. The tier between ordinary sadness and crisis: hopelessness,
    # worthlessness, harsh self-blame. Adds a steadying acknowledgement above the
    # analysis. Mutually exclusive with crisis_support, which takes precedence.
    distress_support: bool = False
    steadying_message: str = ""

    grounding_evidence: list[str] = Field(default_factory=list)
    grounding_sources: list[GroundingSource] = Field(default_factory=list)
    grounding_mode: str | None = None
    retrieval_top_k: int | None = Field(default=None, ge=0)

    uncertainties: list[str] = Field(default_factory=list)
