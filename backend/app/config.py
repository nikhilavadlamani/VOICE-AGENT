from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def _bootstrap_env() -> None:
    load_dotenv(PROJECT_ROOT / ".env")
    creds = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
    if creds and not Path(creds).is_absolute():
        resolved = PROJECT_ROOT / creds
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(resolved)


_bootstrap_env()


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gcp_project_id: str = Field(
        default="",
        validation_alias="GCP_PROJECT_ID",
    )
    google_cloud_project: str = Field(
        default="",
        validation_alias="GOOGLE_CLOUD_PROJECT",
    )
    bigquery_dataset: str = Field(
        default="Voice_Agent",
        validation_alias="BIGQUERY_DATASET",
    )
    bigquery_table: str = Field(
        default="healthcare_data",
        validation_alias="BIGQUERY_TABLE",
    )
    bigquery_location: str | None = Field(
        default=None,
        validation_alias="BIGQUERY_LOCATION",
    )
    google_application_credentials: str = Field(
        default="",
        validation_alias="GOOGLE_APPLICATION_CREDENTIALS",
    )
    gemini_backend: str = Field(default="vertex", validation_alias="GEMINI_BACKEND")
    vertex_ai_location: str = Field(
        default="us-central1",
        validation_alias="VERTEX_AI_LOCATION",
    )
    gemini_model: str = Field(default="gemini-2.5-flash", validation_alias="GEMINI_MODEL")
    google_api_key: str = Field(default="", validation_alias="GOOGLE_API_KEY")
    speech_language_code: str = Field(
        default="en-US",
        validation_alias="SPEECH_LANGUAGE_CODE",
    )
    tts_voice_name: str = Field(
        default="en-US-Neural2-F",
        validation_alias="TTS_VOICE_NAME",
    )
    backend_host: str = Field(default="0.0.0.0", validation_alias="BACKEND_HOST")
    backend_port: int = Field(default=8000, validation_alias="BACKEND_PORT")
    cors_origins: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        validation_alias="CORS_ORIGINS",
    )
    app_env: str = Field(default="development", validation_alias="APP_ENV")
    log_level: str = Field(default="INFO", validation_alias="LOG_LEVEL")
    max_query_rows: int = Field(default=1000, validation_alias="MAX_QUERY_ROWS")
    max_bytes_billed: int = Field(
        default=100_000_000,
        validation_alias="MAX_BYTES_BILLED",
    )

    @property
    def project_id(self) -> str:
        return self.gcp_project_id or self.google_cloud_project

    @property
    def fq_table(self) -> str:
        return f"{self.project_id}.{self.bigquery_dataset}.{self.bigquery_table}"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def credentials_path(self) -> Path:
        path = Path(self.google_application_credentials)
        if not path.is_absolute():
            path = PROJECT_ROOT / path
        return path


@lru_cache
def get_settings() -> Settings:
    return Settings()
