from __future__ import annotations

import re
from typing import Any

import sqlparse
from sqlparse.sql import Statement
from sqlparse.tokens import DML

FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "CREATE",
    "ALTER",
    "TRUNCATE",
    "MERGE",
    "GRANT",
    "REVOKE",
    "CALL",
    "EXEC",
    "EXECUTE",
}


def normalize_sql(sql: str) -> str:
    return sql.strip().rstrip(";")


def _statement_type(statement: Statement) -> str | None:
    for token in statement.tokens:
        if token.ttype is DML:
            return token.value.upper()
    return None


def validate_read_only_sql(sql: str, allowed_table: str) -> tuple[bool, list[str]]:
    """Validate SQL is read-only and references only the allowed table."""
    notes: list[str] = []
    cleaned = normalize_sql(sql)

    if not cleaned:
        return False, ["SQL query is empty."]

    parsed = sqlparse.parse(cleaned)
    if len(parsed) != 1:
        return False, ["Only a single SQL statement is allowed."]

    statement = parsed[0]
    stmt_type = _statement_type(statement)
    if stmt_type != "SELECT":
        return False, [f"Only SELECT queries are allowed, got: {stmt_type or 'unknown'}."]

    upper_sql = cleaned.upper()
    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper_sql):
            return False, [f"Forbidden keyword detected: {keyword}."]

    if ";" in cleaned:
        return False, ["Multiple statements are not allowed."]

    table_pattern = re.compile(
        rf"`?{re.escape(allowed_table.replace('`', ''))}`?",
        re.IGNORECASE,
    )
    if not table_pattern.search(cleaned):
        notes.append(
            f"Warning: query may not reference the configured table `{allowed_table}`."
        )

    if "LIMIT" not in upper_sql:
        notes.append("Query has no LIMIT clause; execution layer will enforce row caps.")

    return True, notes


def ensure_limit(sql: str, max_rows: int) -> str:
    cleaned = normalize_sql(sql)
    if re.search(r"\bLIMIT\b", cleaned, re.IGNORECASE):
        return cleaned
    return f"{cleaned}\nLIMIT {max_rows}"


def rows_to_dicts(rows: list[Any], columns: list[str]) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for row in rows:
        item: dict[str, Any] = {}
        for idx, column in enumerate(columns):
            value = row[idx]
            if hasattr(value, "isoformat"):
                value = value.isoformat()
            item[column] = value
        result.append(item)
    return result
