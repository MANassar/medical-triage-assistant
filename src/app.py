import json
import streamlit as st

from triage import triage_message

SAMPLE_FILE_CANDIDATES = [
    "sample_messages.json",
    "../sample_messages.json",
]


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

            st.subheader("Triage Result")
            st.json(result.model_dump())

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