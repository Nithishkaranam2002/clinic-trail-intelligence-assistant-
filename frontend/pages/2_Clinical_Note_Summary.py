import streamlit as st
import requests
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from app.services.pdf_parser import extract_text_from_pdf

st.title("Clinical Note Analyzer")
st.write("Upload a patient clinical note PDF or paste text to extract structured information.")

SAMPLE_NOTE = """52-year-old female with confirmed breast cancer (Stage II) presents 
with fatigue and mild chest discomfort. Currently taking tamoxifen 20mg daily. 
History of hypertension managed with lisinopril. No severe liver disease reported. 
Last lab results show WBC 4.2, HGB 11.8, platelets 180. ECOG performance status 1."""

if st.button("Load Sample Note"):
    st.session_state["note_text"] = SAMPLE_NOTE

uploaded_file = st.file_uploader(
    "Upload a clinical note PDF",
    type=["pdf"],
    help="Upload a scanned or digital patient clinical note"
)

if uploaded_file:
    with st.spinner("Extracting text from PDF..."):
        file_bytes = uploaded_file.read()
        extracted = extract_text_from_pdf(file_bytes)
    if extracted:
        st.session_state["note_text"] = extracted
        st.success(f"PDF extracted successfully — {len(extracted)} characters found.")
    else:
        st.error("Could not extract text from this PDF. Try a different file.")

note_text = st.text_area(
    "Clinical note text",
    value=st.session_state.get("note_text", ""),
    height=250,
    placeholder="Paste patient clinical note or upload a PDF above..."
)

if st.button("Generate Clinical Note Summary"):
    if not note_text.strip():
        st.warning("Please enter a clinical note or upload a PDF.")
    else:
        with st.spinner("Analyzing clinical note..."):
            response = requests.post(
                "http://127.0.0.1:8000/clinical-notes/summarize",
                json={"note_text": note_text}
            )
        if response.status_code == 200:
            result = response.json()
            st.success("Clinical note summary generated successfully.")
            st.markdown("---")
            st.markdown(result["summary"])
        else:
            st.error("Failed to generate summary. Is the API running?")