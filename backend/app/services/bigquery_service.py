from __future__ import annotations

from functools import lru_cache
from typing import Any

from google.api_core import exceptions as gexc
from google.cloud import bigquery

from backend.app.config import Settings, get_settings
from backend.app.models.schemas import ColumnSchema, TableSchema
from backend.app.services.sql_validator import (
    ensure_limit,
    normalize_sql,
    rows_to_dicts,
    validate_read_only_sql,
)

CATEGORICAL_COLUMNS = {
    "Gender",
    "Blood Type",
    "Medical Condition",
    "Admission Type",
    "Test Results",
    "Insurance Provider",
}


class BigQueryService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        client_kwargs: dict[str, Any] = {"project": self.settings.project_id}
        if self.settings.bigquery_location:
            client_kwargs["location"] = self.settings.bigquery_location
        self.client = bigquery.Client(**client_kwargs)

    @property
    def fq_table(self) -> str:
        return self.settings.fq_table

    def ping(self) -> str:
        try:
            self.client.get_dataset(self.settings.bigquery_dataset)
            return "ok"
        except gexc.GoogleAPIError as exc:
            return f"error: {exc}"

    def get_table_schema(self) -> TableSchema:
        table = self.client.get_table(self.fq_table)
        columns: list[ColumnSchema] = []
        for field in table.schema:
            sample_values: list[str] = []
            if field.name in CATEGORICAL_COLUMNS:
                sample_values = self._sample_distinct_values(field.name)
            columns.append(
                ColumnSchema(
                    name=field.name,
                    type=field.field_type,
                    mode=field.mode or "NULLABLE",
                    sample_values=sample_values,
                )
            )
        return TableSchema(
            full_name=self.fq_table,
            row_count=table.num_rows,
            columns=columns,
        )

    def _sample_distinct_values(self, column_name: str, limit: int = 8) -> list[str]:
        query = f"""
        SELECT DISTINCT `{column_name}` AS value
        FROM `{self.fq_table}`
        WHERE `{column_name}` IS NOT NULL
        ORDER BY value
        LIMIT {limit}
        """
        try:
            rows = self.client.query(query).result()
            return [str(row.value) for row in rows]
        except gexc.GoogleAPIError:
            return []

    def schema_context_text(self) -> str:
        table = self.get_table_schema()
        lines = [
            f"Table: `{table.full_name}`",
            f"Approximate rows: {table.row_count or 'unknown'}",
            "Columns:",
        ]
        for column in table.columns:
            samples = (
                f" (examples: {', '.join(column.sample_values)})"
                if column.sample_values
                else ""
            )
            lines.append(f"- `{column.name}` ({column.type}){samples}")
        return "\n".join(lines)

    def validate_sql(self, sql: str) -> tuple[bool, list[str]]:
        return validate_read_only_sql(sql, self.fq_table)

    def dry_run(self, sql: str) -> tuple[bool, str | None]:
        job_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
        try:
            job = self.client.query(normalize_sql(sql), job_config=job_config)
            bytes_processed = job.total_bytes_processed or 0
            if bytes_processed > self.settings.max_bytes_billed:
                return (
                    False,
                    f"Estimated bytes processed ({bytes_processed:,}) exceeds cap "
                    f"({self.settings.max_bytes_billed:,}).",
                )
            return True, None
        except gexc.GoogleAPIError as exc:
            return False, str(exc)

    def execute_sql(self, sql: str) -> tuple[list[str], list[dict[str, Any]], int]:
        safe_sql = ensure_limit(normalize_sql(sql), self.settings.max_query_rows)
        job_config = bigquery.QueryJobConfig(
            maximum_bytes_billed=self.settings.max_bytes_billed,
            use_query_cache=True,
        )
        query_job = self.client.query(safe_sql, job_config=job_config)
        rows_iter = query_job.result(max_results=self.settings.max_query_rows)
        columns = [field.name for field in rows_iter.schema]
        raw_rows = [tuple(row.values()) for row in rows_iter]
        dict_rows = rows_to_dicts(raw_rows, columns)
        return columns, dict_rows, len(dict_rows)


@lru_cache
def get_bigquery_service() -> BigQueryService:
    return BigQueryService()
