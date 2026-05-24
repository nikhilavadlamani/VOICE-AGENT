from __future__ import annotations

import base64
import re
from functools import lru_cache

from google.api_core import exceptions as gexc
from google.cloud import speech_v1 as speech
from google.cloud import texttospeech

from backend.app.config import Settings, get_settings


class SpeechServiceError(Exception):
    """Raised when Google Speech APIs are unavailable or misconfigured."""

    def __init__(self, message: str, *, activation_url: str | None = None) -> None:
        super().__init__(message)
        self.activation_url = activation_url


def _parse_api_error(exc: Exception) -> SpeechServiceError:
    message = str(exc)
    url_match = re.search(r"https://console\.developers\.google\.com[^\s\"']+", message)
    activation_url = url_match.group(0) if url_match else None

    if isinstance(exc, gexc.PermissionDenied) and "SERVICE_DISABLED" in message:
        if "speech.googleapis.com" in message:
            detail = (
                "Cloud Speech-to-Text API is not enabled for this GCP project. "
                "Enable it in Google Cloud Console, wait a few minutes, then retry."
            )
        elif "texttospeech.googleapis.com" in message:
            detail = (
                "Cloud Text-to-Speech API is not enabled for this GCP project. "
                "Enable it in Google Cloud Console, wait a few minutes, then retry."
            )
        else:
            detail = "A required Google Cloud speech API is not enabled for this project."
        return SpeechServiceError(detail, activation_url=activation_url)

    return SpeechServiceError(message, activation_url=activation_url)


class SpeechService:
    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.stt_client = speech.SpeechClient()
        self.tts_client = texttospeech.TextToSpeechClient()

    def ping(self) -> str:
        try:
            self.tts_client.list_voices(language_code=self.settings.speech_language_code)
            return "ok"
        except Exception as exc:  # noqa: BLE001
            parsed = _parse_api_error(exc)
            if parsed.activation_url:
                return f"error: {parsed} Enable API: {parsed.activation_url}"
            return f"error: {parsed}"

    def transcribe(self, audio_bytes: bytes, content_type: str = "audio/webm") -> str:
        encoding_map = {
            "audio/webm": speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
            "audio/wav": speech.RecognitionConfig.AudioEncoding.LINEAR16,
            "audio/x-wav": speech.RecognitionConfig.AudioEncoding.LINEAR16,
            "audio/flac": speech.RecognitionConfig.AudioEncoding.FLAC,
            "audio/ogg": speech.RecognitionConfig.AudioEncoding.OGG_OPUS,
            "audio/mpeg": speech.RecognitionConfig.AudioEncoding.MP3,
        }
        encoding = encoding_map.get(content_type.split(";")[0].strip().lower())
        if encoding is None:
            encoding = speech.RecognitionConfig.AudioEncoding.WEBM_OPUS

        config = speech.RecognitionConfig(
            encoding=encoding,
            language_code=self.settings.speech_language_code,
            enable_automatic_punctuation=True,
            model="latest_long",
        )
        audio = speech.RecognitionAudio(content=audio_bytes)
        try:
            response = self.stt_client.recognize(config=config, audio=audio)
        except Exception as exc:  # noqa: BLE001
            raise _parse_api_error(exc) from exc
        transcripts = [
            result.alternatives[0].transcript.strip()
            for result in response.results
            if result.alternatives
        ]
        transcript = " ".join(transcripts).strip()
        if not transcript:
            raise ValueError("Could not transcribe audio. Please speak clearly and retry.")
        return transcript

    def synthesize(self, text: str) -> tuple[bytes, str]:
        synthesis_input = texttospeech.SynthesisInput(text=text)
        voice = texttospeech.VoiceSelectionParams(
            language_code=self.settings.speech_language_code,
            name=self.settings.tts_voice_name,
        )
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=1.0,
            pitch=0.0,
        )
        try:
            response = self.tts_client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config,
            )
        except Exception as exc:  # noqa: BLE001
            raise _parse_api_error(exc) from exc
        return response.audio_content, "audio/mpeg"

    def synthesize_base64(self, text: str) -> tuple[str, str]:
        audio_bytes, content_type = self.synthesize(text)
        return base64.b64encode(audio_bytes).decode("ascii"), content_type


@lru_cache
def get_speech_service() -> SpeechService:
    return SpeechService()
