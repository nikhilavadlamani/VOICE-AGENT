from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.app.agent.graph import get_sql_agent
from backend.app.api.routes.query import _state_to_response
from backend.app.models.schemas import VoiceQueryResponse
from backend.app.services.speech_service import SpeechServiceError, get_speech_service

router = APIRouter(tags=["voice"])


@router.post("/voice/query", response_model=VoiceQueryResponse)
async def voice_query(
    audio: UploadFile = File(...),
) -> VoiceQueryResponse:
    speech = get_speech_service()
    content_type = audio.content_type or "audio/webm"
    audio_bytes = await audio.read()

    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio upload.")

    try:
        transcript = speech.transcribe(audio_bytes, content_type=content_type)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except SpeechServiceError as exc:
        detail = str(exc)
        if exc.activation_url:
            detail = f"{detail} Activation URL: {exc.activation_url}"
        raise HTTPException(status_code=503, detail=detail) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Speech recognition failed: {exc}") from exc

    agent = get_sql_agent()
    try:
        state = agent.run(transcript)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    base_response = _state_to_response(state)
    answer_text = base_response.answer or base_response.error or "I could not generate an answer."
    try:
        audio_base64, audio_content_type = speech.synthesize_base64(answer_text)
    except SpeechServiceError as exc:
        detail = str(exc)
        if exc.activation_url:
            detail = f"{detail} Activation URL: {exc.activation_url}"
        raise HTTPException(status_code=503, detail=detail) from exc

    return VoiceQueryResponse(
        **base_response.model_dump(),
        transcript=transcript,
        audio_base64=audio_base64,
        audio_content_type=audio_content_type,
    )
