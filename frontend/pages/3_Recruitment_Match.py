import streamlit as st
import requests
import json
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from app.services.pdf_parser import extract_text_from_pdf

st.title("Recruitment Eligibility Match")
st.write("Upload or paste a patient note and match against real cancer trials.")

trials_path = "data/sample_trial_docs/trials.json"
if os.path.exists(trials_path):
    with open(trials_path) as f:
        trials = json.load(f)
    trial_options = {t["title"]: t["eligibility"] for t in trials if t.get("eligibility")}
    selected = st.selectbox("Select a real cancer trial from ClinicalTrials.gov", list(trial_options.keys()))
    trial_text = st.text_area("Trial eligibility criteria",
        value=trial_options[selected], height=180)
else:
    st.warning("No trial data. Run: python scripts/ingest_trials.py")
    trial_text = st.text_area("Paste trial document text", height=180)

st.markdown("---")

uploaded_file = st.file_uploader(
    "Upload patient clinical note PDF",
    type=["pdf"],
    help="Upload a real patient clinical note as PDF"
)

if uploaded_file:
    with st.spinner("Extracting text from PDF..."):
        file_bytes = uploaded_file.read()
        extracted = extract_text_from_pdf(file_bytes)
    if extracted:
        st.session_state["rec_note"] = extracted
        st.success(f"PDF extracted — {len(extracted)} characters found.")
    else:
        st.error("Could not extract text. Try a different PDF.")

note_text = st.text_area(
    "Patient clinical note",
    value=st.session_state.get("rec_note", ""),
    height=180,
    placeholder="Paste patient note or upload PDF above..."
)

if st.button("Run Recruitment Match"):
    if not trial_text.strip() or not note_text.strip():
        st.warning("Please provide both trial criteria and patient note.")
    else:
        with st.spinner("Running eligibility match..."):
            response = requests.post(
                "http://127.0.0.1:8000/recruitment/match",
                json={"trial_text": trial_text, "note_text": note_text}
            )
        if response.status_code == 200:
            result = response.json()["result"]
            st.markdown("---")
            if "Likely Eligible" in result and "Not" not in result:
                st.success("✅ Decision: Likely Eligible")
            elif "Likely Not Eligible" in result:
                st.error("❌ Decision: Likely Not Eligible")
            elif "Needs Manual Review" in result:
                st.warning("⚠️ Decision: Needs Manual Review")
            st.markdown(result)
        else:
            st.error("Failed. Is the API running?")