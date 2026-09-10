from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    """LangGraph state for the journal agent.

    `messages` accumulates chat turns. `pending_write` holds a write that
    requires explicit confirmation before it is applied. `tool_trace` is
    appended for observability (Langfuse / SSE).

    Note: we keep this as a plain TypedDict (no langgraph Annotated reducers)
    so routing/unit tests import cleanly without langgraph installed. The
    compiled graph treats messages as an overwrite list per turn via
    run_agent_turn merging.
    """

    messages: list
    namespace: str
    pending_write: dict[str, Any] | None
    awaiting_confirmation: bool
    last_tool: str | None
    tool_trace: list[dict[str, Any]]
    final_response: str | None
