import streamlit as st
import requests
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from app.services.pdf_parser import extract_text_from_pdf

st.title("Adverse Event Classifier")
st.write("Upload a patient PDF or paste a note to classify adverse events using CTCAE v5.0.")

SAMPLE_NOTE_GRADE2 = """Patient: 58-year-old male with Stage III NSCLC on pembrolizumab.
Persistent nausea, 3-4 vomiting episodes daily. Mild fatigue.
Peripheral neuropathy — tingling in hands. BP: 145/92.
WBC 2.8, HGB 10.2, Platelets 95."""

SAMPLE_NOTE_GRADE4 = """Patient: 62-year-old female with metastatic breast cancer on capecitabine.
Emergency visit. Severe diarrhea 10+ episodes, blood in stool. Severe dehydration.
Hand-foot syndrome grade 4 — blistering, unable to walk. Severe abdominal cramping.
Temp: 38.9°C. BP: 88/60. WBC: 0.8 (neutropenia). Immediate hospitalization required."""

col1, col2 = st.columns(2)
with col1:
    if st.button("Load Grade 2 Sample"):
        st.session_state["ae_note"] = SAMPLE_NOTE_GRADE2
with col2:
    if st.button("Load Grade 4 Sample (Critical)"):
        st.session_state["ae_note"] = SAMPLE_NOTE_GRADE4

uploaded_file = st.file_uploader(
    "Upload patient clinical note PDF",
    type=["pdf"],
    help="Upload a real oncology patient note as PDF"
)

if uploaded_file:
    with st.spinner("Extracting text from PDF..."):
        file_bytes = uploaded_file.read()
        extracted = extract_text_from_pdf(file_bytes)
    if extracted:
        st.session_state["ae_note"] = extracted
        st.success(f"PDF extracted — {len(extracted)} characters found.")
    else:
        st.error("Could not extract text. Try a different PDF.")

note_text = st.text_area(
    "Patient clinical note",
    value=st.session_state.get("ae_note", ""),
    height=250,
    placeholder="Paste note or upload PDF above..."
)

if st.button("Classify Adverse Events"):
    if not note_text.strip():
        st.warning("Please enter a clinical note or upload a PDF.")
    else:
        with st.spinner("Classifying using CTCAE v5.0..."):
            response = requests.post(
                "http://127.0.0.1:8000/adverse-events/classify",
                json={"note_text": note_text}
            )
        if response.status_code == 200:
            result = response.json()

            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Events Found", result["total_events"])
            with col2:
                grade = result["most_severe_grade"]
                color = "🟢" if grade <= 1 else "🟡" if grade == 2 else "🟠" if grade == 3 else "🔴"
                st.metric("Most Severe Grade", f"{color} Grade {grade}")
            with col3:
                if result["requires_immediate_action"]:
                    st.metric("Immediate Action", "🚨 YES")
                else:
                    st.metric("Immediate Action", "✅ NO")

            if result["requires_immediate_action"]:
                st.error("🚨 CRITICAL: Grade 4/5 events detected. Escalate immediately.")
            elif result["most_severe_grade"] == 3:
                st.warning("⚠️ Grade 3 events detected. Dose modification may be required.")
            else:
                st.success("✅ No critical events. Routine monitoring recommended.")

            st.markdown("---")
            st.subheader("Full CTCAE Classification")
            st.markdown(result["classification"])
        else:
            st.error("Classification failed. Is the API running?")