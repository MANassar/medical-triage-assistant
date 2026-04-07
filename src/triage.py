import json
import os

from dotenv import load_dotenv
from openai import OpenAI
from schemas import TriageResult
from prompts import SYSTEM_PROMPT

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
MOCK_MODE = os.getenv("MOCK_MODE", "false").lower() == "true"

client = OpenAI(api_key=API_KEY)


def _build_mock_triage_result(message: str) -> TriageResult:
    return TriageResult(
        category="appointment",
        urgency="low",
        patient_name="Mock Patient",
        callback_number="555-0100",
        requested_action="Schedule or confirm an appointment based on the incoming message.",
        summary_for_staff=(
            "Mock mode is enabled, so this triage result was generated locally "
            "without calling the OpenAI API."
        ),
        draft_reply=(
            "Thanks for contacting the practice. We received your message and a staff "
            "member will review it shortly."
        ),
        confidence=0.7,
        human_review_required=False,
        review_reason=(
            f"Mocked response generated for testing. Original message preview: {message[:120]}"
        ),
    )


def triage_message(message: str) -> TriageResult:
    if MOCK_MODE:
        return _build_mock_triage_result(message)

    if not API_KEY:
        raise ValueError("Missing OPENAI_API_KEY in .env file")

    response = client.responses.parse(
        model=MODEL,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Triage this message:\n\n{message}"
            }
        ],
        text_format=TriageResult,
    )

    return response.output_parsed
