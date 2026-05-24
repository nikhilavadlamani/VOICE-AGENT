from __future__ import annotations

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):
    question: str
    intent: str
    schema_context: str
    sql: str
    validation_notes: list[str]
    validation_error: str | None
    columns: list[str]
    rows: list[dict[str, Any]]
    row_count: int
    answer: str
    error: str | None
    retry_count: int
