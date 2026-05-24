from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    environment: str
    project_id: str
    bigquery_table: str
    gemini_model: str
    services: dict[str, str]


class ColumnSchema(BaseModel):
    name: str
    type: str
    mode: str = "NULLABLE"
    sample_values: list[str] = Field(default_factory=list)


class TableSchema(BaseModel):
    full_name: str
    row_count: int | None = None
    columns: list[ColumnSchema]


class SchemaResponse(BaseModel):
    tables: list[TableSchema]


class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)


class QueryResponse(BaseModel):
    question: str
    intent: str
    sql: str
    answer: str
    columns: list[str] = Field(default_factory=list)
    rows: list[dict[str, Any]] = Field(default_factory=list)
    row_count: int = 0
    validation_notes: list[str] = Field(default_factory=list)
    error: str | None = None


class VoiceQueryResponse(QueryResponse):
    transcript: str
    audio_base64: str
    audio_content_type: str = "audio/mpeg"
