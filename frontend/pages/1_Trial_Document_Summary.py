import streamlit as st
import requests
import io
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from app.services.pdf_parser import extract_text_from_pdf

st.title("Trial Document Analyzer")
st.write("Upload a real trial PDF or paste text to generate a structured summary.")

SAMPLE_TRIAL = """Phase II clinical trial studying the efficacy of pembrolizumab 
in patients with advanced non-small cell lung cancer (NSCLC). 

Inclusion Criteria:
- Age 18 or older
- Confirmed NSCLC diagnosis (stage III or IV)
- ECOG performance status 0-2
- Adequate organ function

Exclusion Criteria:
- Prior immunotherapy treatment
- Active autoimmune disease
- Severe liver dysfunction
- Pregnant or breastfeeding"""

if st.button("Load Sample Trial"):
    st.session_state["trial_text"] = SAMPLE_TRIAL

uploaded_file = st.file_uploader(
    "Upload a trial document PDF",
    type=["pdf"],
    help="Upload any cancer clinical trial protocol PDF"
)

if uploaded_file:
    with st.spinner("Extracting text from PDF..."):
        file_bytes = uploaded_file.read()
        extracted = extract_text_from_pdf(file_bytes)
    if extracted:
        st.session_state["trial_text"] = extracted
        st.success(f"PDF extracted successfully — {len(extracted)} characters found.")
    else:
        st.error("Could not extract text from this PDF. Try a different file.")

trial_text = st.text_area(
    "Trial document text",
    value=st.session_state.get("trial_text", ""),
    height=250,
    placeholder="Paste trial protocol or upload a PDF above..."
)

if st.button("Generate Trial Summary"):
    if not trial_text.strip():
        st.warning("Please enter trial text or upload a PDF.")
    else:
        with st.spinner("Generating summary..."):
            response = requests.post(
                "http://127.0.0.1:8000/trial-docs/summarize",
                json={"trial_text": trial_text}
            )
        if response.status_code == 200:
            result = response.json()
            st.success("Summary generated successfully.")
            st.markdown("---")
            st.markdown(result["summary"])
        else:
            st.error("Failed to generate summary. Is the API running?")