# Medical Practice Inbox Triage Assistant

A Streamlit prototype for helping medical-practice staff organize incoming patient and administrative messages. It can transcribe a recorded or uploaded audio message, classify the resulting text, extract key details, and produce a structured triage result and draft administrative reply.

> **Safety notice:** This is workflow-support software, not a clinical decision-making tool. It does not diagnose, provide medical advice, or replace staff or clinician judgment. High-risk, unclear, medication-related, legal, billing, insurance, or urgent-symptom messages must be reviewed by a qualified human before action.

## What it does

- Accepts pasted text, uploaded audio, or a microphone recording.
- Transcribes supported audio with the OpenAI transcription API, preserving the spoken language.
- Supports automatic language detection or an explicit Arabic, English, or German transcription language.
- Classifies messages into administrative categories and assigns low, medium, or high urgency.
- Extracts a patient name and callback number when present.
- Summarizes the requested action for staff and drafts a polite administrative reply.
- Flags results that need human review, including low-confidence results.
- Includes sample messages and a no-API mock mode for local UI testing.

## How it works

```text
Typed message ───────────────────────────────────┐
                                                  ├─> structured triage ─> staff-facing result
Audio upload or microphone recording ─> transcript┘
```

1. Staff supply a message as text or audio.
2. For audio, the app sends a temporary local copy to OpenAI's transcription API.
3. The message is sent to the OpenAI Responses API with safety-focused triage instructions.
4. The response is parsed into the `TriageResult` Pydantic model and shown in both readable and JSON forms.

## Requirements

- Python 3.10 or newer
- An OpenAI API key (unless using mock mode)

## Setup

```bash
git clone <your-repository-url>
cd medical-triage-assistant
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the repository root:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
OPENAI_TRANSCRIPTION_MODEL=gpt-4o-mini-transcribe
MOCK_MODE=false
```

Run the app from the repository root:

```bash
streamlit run src/app.py
```

Streamlit will print the local URL to open in a browser.

### Mock mode

For a UI-only run that does not call the Responses API, set:

```env
MOCK_MODE=true
```

Mock mode applies to message triage. Audio transcription still requires `OPENAI_API_KEY`, because transcription is performed through the OpenAI API.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | — | Required for live triage and audio transcription. |
| `OPENAI_MODEL` | `gpt-4.1-mini` | Model used for structured message triage. |
| `OPENAI_TRANSCRIPTION_MODEL` | `gpt-4o-mini-transcribe` | Model used to transcribe audio. |
| `MOCK_MODE` | `false` | Set to `true` to return a local, fixed triage result. |

## Audio input

The UI accepts microphone recordings and uploads with these extensions:

`flac`, `m4a`, `mp3`, `mp4`, `mpeg`, `mpga`, `ogg`, `wav`, and `webm`.

When both an upload and recording are present, the microphone recording takes precedence. The temporary file created for an uploaded audio transcription is removed after the request completes.

## Triage result

Each result conforms to `TriageResult` and includes:

- `category`: `appointment`, `billing`, `prescription`, `referral`, `admin_document`, `symptoms_urgent`, `lab_results`, or `other`
- `urgency`: `low`, `medium`, or `high`
- `patient_name` and `callback_number`, when detected
- `requested_action` and `summary_for_staff`
- `draft_reply`
- `confidence`
- `human_review_required` and `review_reason`

The interface also requires a visible review indication when confidence is below `0.75`.

## Project structure

```text
medical-triage-assistant/
├── src/
│   ├── app.py          # Streamlit interface and audio-input handling
│   ├── audio_utils.py  # OpenAI transcription helper
│   ├── prompts.py      # Triage safety and classification instructions
│   ├── schemas.py      # Pydantic response schema
│   └── triage.py       # Responses API and mock-mode integration
├── sample_messages.json
├── requirements.txt
└── README.md
```

## Operational considerations

- Do not treat generated category, urgency, extracted details, or replies as authoritative medical or administrative decisions.
- Confirm patient identity and contact details through approved practice procedures.
- Review urgent symptoms, prescription or dosage changes, ambiguity, and low-confidence results before taking action.
- Assess privacy, retention, access-control, audit, consent, and regulatory requirements before using real patient data in a production setting.

## License

No license has been specified for this repository.
