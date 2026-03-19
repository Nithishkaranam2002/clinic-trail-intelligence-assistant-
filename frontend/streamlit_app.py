import streamlit as st
import requests

st.set_page_config(page_title="Clinical Trial Intelligence Assistant", layout="wide")
st.title("Clinical Trial Intelligence Assistant")

page = st.sidebar.radio(
    "Go to",
    ["Home", "Trial Document Summary", "Clinical Note Summary", "Recruitment Match"]
)

if page == "Home":
    st.header("Project Overview")
    st.write("This application is a lightweight AI assistant for clinical trial workflows.")
    st.subheader("Modules")
    st.write("• Trial document summarization")
    st.write("• Clinical note summarization")
    st.write("• Recruitment eligibility matching")

elif page == "Trial Document Summary":
    st.header("Trial Document Summary")
    trial_text = st.text_area(
        "Paste trial document text here",
        height=250,
        placeholder="Paste trial protocol or trial description..."
    )
    if st.button("Generate Trial Summary"):
        if not trial_text.strip():
            st.warning("Please enter trial text.")
        else:
            with st.spinner("Generating summary..."):
                response = requests.post(
                    "http://127.0.0.1:8000/trial-docs/summarize",
                    json={"trial_text": trial_text}
                )
            if response.status_code == 200:
                result = response.json()
                st.success("Summary generated successfully.")
                st.text_area("Summary Output", result["summary"], height=220)
            else:
                st.error("Failed to generate trial summary.")

elif page == "Clinical Note Summary":
    st.header("Clinical Note Summary")
    note_text = st.text_area(
        "Paste clinical note here",
        height=250,
        placeholder="Paste patient clinical note..."
    )
    if st.button("Generate Clinical Note Summary"):
        if not note_text.strip():
            st.warning("Please enter clinical note text.")
        else:
            with st.spinner("Analyzing clinical note..."):
                response = requests.post(
                    "http://127.0.0.1:8000/clinical-notes/summarize",
                    json={"note_text": note_text}
                )
            if response.status_code == 200:
                result = response.json()
                st.success("Clinical note summary generated successfully.")
                st.text_area("Clinical Note Summary Output", result["summary"], height=220)
            else:
                st.error("Failed to generate clinical note summary.")

elif page == "Recruitment Match":
    st.header("Recruitment Eligibility Match")
    st.write("Compare a trial's eligibility criteria against a patient's clinical note.")
    trial_text = st.text_area(
        "Paste trial document text",
        height=220,
        placeholder="Paste trial eligibility criteria or description..."
    )
    note_text = st.text_area(
        "Paste patient clinical note",
        height=220,
        placeholder="Paste patient clinical note..."
    )
    if st.button("Run Recruitment Match"):
        if not trial_text.strip() or not note_text.strip():
            st.warning("Please enter both trial text and clinical note.")
        else:
            with st.spinner("Running eligibility match..."):
                response = requests.post(
                    "http://127.0.0.1:8000/recruitment/match",
                    json={
                        "trial_text": trial_text,
                        "note_text": note_text
                    }
                )
            if response.status_code == 200:
                result = response.json()
                st.success("Recruitment match generated successfully.")
                st.text_area("Recruitment Match Output", result["result"], height=250)
            else:
                st.error("Failed to generate recruitment match.")