from __future__ import annotations

from fastapi import APIRouter

from backend.app.config import get_settings
from backend.app.models.schemas import HealthResponse
from backend.app.services.bigquery_service import get_bigquery_service
from backend.app.services.speech_service import get_speech_service

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    settings = get_settings()
    bq = get_bigquery_service()
    speech = get_speech_service()

    return HealthResponse(
        status="ok",
        environment=settings.app_env,
        project_id=settings.project_id,
        bigquery_table=settings.fq_table,
        gemini_model=settings.gemini_model,
        services={
            "bigquery": bq.ping(),
            "speech": speech.ping(),
            "gemini": "configured" if settings.gemini_backend else "missing",
        },
    )
