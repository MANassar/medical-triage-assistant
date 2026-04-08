import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
TRANSCRIPTION_MODEL = os.getenv("OPENAI_TRANSCRIPTION_MODEL", "gpt-4o-mini-transcribe")

client = OpenAI(api_key=API_KEY)
DEFAULT_TRANSCRIPTION_PROMPT = (
    "You will recieve an audio file in either arabic or english. Transcribe the audio exactly as spoken. "
    "Detect the spoken language automatically. "
    "Return the transcript in the original spoken language only. "
    "Do not translate to English. "
    "If the speaker is using Arabic, return Arabic script."
)


def transcribe_audio_file(
    audio_file_path: str,
    *,
    language: str | None = None,
    prompt: str | None = None,
) -> str:
    """Transcribe a local audio file to text with the OpenAI audio API."""

    if not API_KEY:
        raise ValueError("Missing OPENAI_API_KEY in .env file")

    path = Path(audio_file_path)
    if not path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_file_path}")

    if not path.is_file():
        raise ValueError(f"Expected a file path, got: {audio_file_path}")

    request_args = {
        "model": TRANSCRIPTION_MODEL,
    }
    if language is not None:
        request_args["language"] = language
    request_args["prompt"] =  DEFAULT_TRANSCRIPTION_PROMPT

    with path.open("rb") as audio_file:
        transcript = client.audio.transcriptions.create(
            file=audio_file,
            **request_args,
        )

    return transcript.text
