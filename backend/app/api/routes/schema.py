from __future__ import annotations

from fastapi import APIRouter

from backend.app.models.schemas import SchemaResponse
from backend.app.services.bigquery_service import get_bigquery_service

router = APIRouter(tags=["schema"])


@router.get("/schema", response_model=SchemaResponse)
def get_schema() -> SchemaResponse:
    bq = get_bigquery_service()
    table = bq.get_table_schema()
    return SchemaResponse(tables=[table])
