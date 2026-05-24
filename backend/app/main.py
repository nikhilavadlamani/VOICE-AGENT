from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.routes import health, query, schema, voice
from backend.app.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Voice Agent SQL API",
    description="LangGraph-powered BigQuery SQL agent with voice support",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(schema.router, prefix="/api")
app.include_router(query.router, prefix="/api")
app.include_router(voice.router, prefix="/api")


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Voice Agent SQL API", "docs": "/docs"}
