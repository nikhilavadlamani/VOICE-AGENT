from __future__ import annotations

import pytest

from backend.app.services.sql_validator import ensure_limit, normalize_sql, validate_read_only_sql

ALLOWED = "project.dataset.healthcare_data"


def test_validate_select_query_ok() -> None:
    sql = "SELECT `Hospital`, COUNT(*) AS total FROM `project.dataset.healthcare_data` GROUP BY 1 LIMIT 10"
    valid, notes = validate_read_only_sql(sql, ALLOWED)
    assert valid is True
    assert isinstance(notes, list)


def test_reject_dml_query() -> None:
    sql = "DELETE FROM `project.dataset.healthcare_data` WHERE 1=1"
    valid, notes = validate_read_only_sql(sql, ALLOWED)
    assert valid is False
    assert any("SELECT" in note for note in notes)


def test_reject_multiple_statements() -> None:
    sql = "SELECT 1; SELECT 2"
    valid, notes = validate_read_only_sql(sql, ALLOWED)
    assert valid is False
    assert any("single" in note.lower() for note in notes)


def test_ensure_limit_appends_limit() -> None:
    sql = "SELECT * FROM `project.dataset.healthcare_data`"
    limited = ensure_limit(sql, 100)
    assert "LIMIT 100" in limited


def test_normalize_sql_strips_semicolon() -> None:
    assert normalize_sql("SELECT 1;") == "SELECT 1"
