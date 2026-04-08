import json
import tempfile
from pathlib import Path

import streamlit as st

from audio_utils import transcribe_audio_file
from triage import triage_message

SAMPLE_FILE_CANDIDATES = [
    "sample_messages.json",
    "../sample_messages.json",
]
SUPPORTED_AUDIO_EXTENSIONS = {
    ".flac",
    ".m4a",
    ".mp3",
    ".mp4",
    ".mpeg",
    ".mpga",
    ".ogg",
    ".wav",
    ".webm",
}
SUPPORTED_AUDIO_MIME_TYPES = {
    "audio/flac",
    "audio/m4a",
    "audio/mp3",
    "audio/mp4",
    "audio/mpeg",
    "audio/ogg",
    "audio/wav",
    "audio/webm",
    "audio/x-m4a",
    "audio/x-wav",
    "video/mp4",
}
TRANSCRIPTION_LANGUAGE_OPTIONS = {
    "Auto-detect": None,
    "Arabic": "ar",
    "English": "en",
    "German": "de",
}


def load_sample_messages():
    for path in SAMPLE_FILE_CANDIDATES:
        try:
            with open(path, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            continue
    return None

def load_selected_sample(sample_message: str):
    st.session_state["pending_message_input"] = sample_message


def validate_uploaded_audio(uploaded_file) -> str | None:
    if uploaded_file is None:
        return "Please choose an audio file to upload."

    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix not in SUPPORTED_AUDIO_EXTENSIONS:
        return (
            "Unsupported file type. Please upload one of: "
            f"{', '.join(sorted(SUPPORTED_AUDIO_EXTENSIONS))}."
        )

    if uploaded_file.size == 0:
        return "The uploaded file is empty."

    if uploaded_file.type and uploaded_file.type not in SUPPORTED_AUDIO_MIME_TYPES:
        return f"Uploaded file does not appear to be supported audio: {uploaded_file.type}"

    return None


def transcribe_uploaded_audio(uploaded_file, language: str | None = None) -> str:
    suffix = Path(uploaded_file.name).suffix.lower()
    temp_path: Path | None = None

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(uploaded_file.getbuffer())
            temp_path = Path(temp_file.name)

        return transcribe_audio_file(str(temp_path), language=language)
    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()


def transcribe_audio_source(audio_source, language: str | None = None) -> str:
    validation_error = validate_uploaded_audio(audio_source)
    if validation_error:
        raise ValueError(validation_error)

    return transcribe_uploaded_audio(audio_source, language=language)


st.set_page_config(page_title="Medical Practice Inbox Triage Assistant", layout="wide")

st.title("Medical Practice Inbox Triage Assistant")
st.write(
    "Prototype for AI-assisted triage of inbound medical practice messages. "
    "This tool supports staff workflow and always requires human judgment where appropriate."
)

if "message_input" not in st.session_state:
    st.session_state["message_input"] = ""

if "pending_message_input" in st.session_state:
    st.session_state["message_input"] = st.session_state.pop("pending_message_input")

st.subheader("Audio Input")
upload_col, mic_col = st.columns(2)

with upload_col:
    uploaded_audio = st.file_uploader(
        "Upload an audio file",
        type=[extension.lstrip(".") for extension in sorted(SUPPORTED_AUDIO_EXTENSIONS)],
    )

with mic_col:
    recorded_audio = st.audio_input("Record with microphone")

selected_language_label = st.selectbox(
    "Transcription language",
    options=list(TRANSCRIPTION_LANGUAGE_OPTIONS.keys()),
    index=0,
    help="Use Auto-detect to let OpenAI identify the spoken language automatically and keep the transcript in the original language.",
)
st.caption("If the recording is Arabic, the transcript should stay in Arabic rather than being translated.")

audio_source = recorded_audio if recorded_audio is not None else uploaded_audio

if st.button("Transcribe audio"):
    if recorded_audio is not None and uploaded_audio is not None:
        st.info("Using the microphone recording for transcription because both audio inputs were provided.")

    try:
        with st.spinner("Transcribing audio..."):
            transcript = transcribe_audio_source(
                audio_source,
                language=TRANSCRIPTION_LANGUAGE_OPTIONS[selected_language_label],
            )

        st.session_state["message_input"] = transcript
        st.success("Audio transcribed successfully. The text area has been updated.")
        st.rerun()
    except Exception as e:
        st.error(f"Transcription error: {e}")

message = st.text_area(
    "Paste patient/practice message here",
    height=180,
    key="message_input",
)

if st.button("Run triage"):
    if not message.strip():
        st.warning("Please enter a message.")
    else:
        try:
            with st.spinner("Analyzing message..."):
                result = triage_message(st.session_state["message_input"])

            st.subheader("Readable View")
            col1, col2 = st.columns(2)

            with col1:
                st.metric("Category", result.category)
                st.metric("Urgency", result.urgency)
                st.metric("Confidence", f"{result.confidence:.2f}")

            with col2:
                st.metric("Human Review Required", "Yes" if result.human_review_required or result.confidence<0.75 else "No")
                st.write("**Review Reason:**", result.review_reason or "None")

            st.write("**Patient Name:**", result.patient_name or "Not detected")
            st.write("**Callback Number:**", result.callback_number or "Not detected")
            st.write("**Requested Action:**", result.requested_action)
            st.write("**Summary for Staff:**", result.summary_for_staff)
            st.write("**Draft Reply:**", result.draft_reply)
            
            st.subheader("Triage Result")
            st.json(result.model_dump())

        except Exception as e:
            st.error(f"Error: {e}")

st.divider()
st.subheader("Optional Test Messages")

sample_messages = load_sample_messages()

if sample_messages is None:
    st.info("sample_messages.json not found yet.")
else:
    st.caption(
        "Click a sample button to load its text into the main input box. "
        "No API call happens until you click 'Run triage'."
    )

    columns = st.columns(3)
    for index, item in enumerate(sample_messages):
        with columns[index % 3]:
            if st.button(f"Load sample #{item['id']}"):
                load_selected_sample(item["message"])
                st.rerun()
