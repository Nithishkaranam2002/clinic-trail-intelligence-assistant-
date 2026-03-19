import streamlit as st

st.set_page_config(page_title="Clinical Trial Intelligence Assistant", layout="wide")
st.title("Clinical Trial Intelligence Assistant")
st.write("A lightweight AI proof-of-concept for clinical trial workflow support.")

st.subheader("Project Purpose")
st.write(
    "This application helps research teams quickly review trial documents, "
    "summarize patient clinical notes, and perform preliminary recruitment eligibility matching."
)

st.subheader("Core Modules")
st.success("✅ Trial Document Analyzer — Summarizes clinical trial protocols")
st.success("✅ Clinical Note Analyzer — Extracts structured info from patient notes")
st.success("✅ Recruitment Eligibility Match — Matches patient against trial criteria")

st.subheader("Tech Stack")
st.code("FastAPI  •  Streamlit  •  OpenAI GPT-4o-mini  •  Python")

st.subheader("API Endpoints")
st.code(
    "POST /trial-docs/summarize\n"
    "POST /clinical-notes/summarize\n"
    "POST /recruitment/match"
)