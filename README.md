# Medical Practice Inbox Triage Assistant

A small Streamlit prototype that helps medical practice staff triage inbound administrative messages with the OpenAI API.

The app is designed to:
- classify incoming messages
- estimate urgency
- extract useful details like patient name and callback number
- summarize the request for staff
- draft a polite administrative reply
- flag cases that should receive human review

This tool is for workflow support only. It does not diagnose, provide medical advice, or replace clinical judgment.

## Features

- Streamlit UI for pasting and triaging inbound messages
- Structured AI output using a Pydantic schema
- Built-in sample messages for quick testing
- Mock mode for local development without API calls
- Safety-oriented prompt rules for urgent symptoms and review escalation

## Tech Stack

- Python
- Streamlit
- OpenAI Python SDK
- Pydantic
- python-dotenv

## Project Structure

```text
medical-triage-assistant/
├── src/
│   ├── app.py
│   ├── prompts.py
│   ├── schemas.py
│   └── triage.py
├── sample_messages.json
├── requirements.txt
└── README.md
```

## Setup

1. Clone the repository:

```bash
git clone <your-repo-url>
cd medical-triage-assistant
```

2. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4.1-mini
MOCK_MODE=false
```

## Running The App

From the project root:

```bash
streamlit run src/app.py
```

Then open the local Streamlit URL shown in your terminal.

## Environment Variables

- `OPENAI_API_KEY`: Required unless `MOCK_MODE=true`
- `OPENAI_MODEL`: Optional, defaults to `gpt-4.1-mini`
- `MOCK_MODE`: Optional, set to `true` to return a local mock triage result without calling the API

## How It Works

1. A staff member pastes a patient or practice message into the Streamlit app.
2. The app sends the message to the triage logic in `src/triage.py`.
3. The OpenAI Responses API returns structured output mapped to the `TriageResult` schema.
4. The UI displays both raw JSON and a readable summary for staff.

## Output Schema

The app returns:

- `category`
- `urgency`
- `patient_name`
- `callback_number`
- `requested_action`
- `summary_for_staff`
- `draft_reply`
- `confidence`
- `human_review_required`
- `review_reason`

## Sample Use Cases

- Appointment booking requests
- Billing questions
- Prescription renewal requests
- Referral requests
- Lab result follow-ups
- Urgent symptom messages that need escalation

## Notes

- Messages involving urgent symptoms should always be reviewed by a human.
- Medication or dosage-change requests should be flagged for review.
- Low-confidence outputs should not be actioned without staff review.
- This repository is currently a prototype and may need additional guardrails before production use.

## License

Add your preferred license here.
