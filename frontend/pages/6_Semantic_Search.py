import streamlit as st
import requests

st.title("Semantic Search")
st.write("Search previously processed trials and clinical notes using natural language — powered by ChromaDB.")

tab1, tab2 = st.tabs(["Search Trials", "Search Clinical Notes"])

with tab1:
    st.subheader("Search Similar Trials")
    st.caption("Searches all trial documents you have previously processed.")

    trial_query = st.text_area(
        "Describe what you are looking for",
        height=120,
        placeholder="e.g. BRAF mutated melanoma with prior BRAF inhibitor resistance...",
        key="trial_query"
    )

    n_trials = st.slider("Number of results", 1, 5, 3, key="n_trials")

    if st.button("Search Trials"):
        if not trial_query.strip():
            st.warning("Please enter a search query.")
        else:
            with st.spinner("Searching vector database..."):
                response = requests.post(
                    "http://127.0.0.1:8000/search/trials",
                    json={"query": trial_query, "n_results": n_trials}
                )
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                if not results:
                    st.info("No trials found yet. Process some trials first using the Trial Document Summary page.")
                else:
                    st.success(f"Found {len(results)} similar trials.")
                    for i, r in enumerate(results):
                        similarity = round((1 - r.get("distance", 1)) * 100, 1)
                        with st.expander(f"Result {i+1} — Similarity: {similarity}%"):
                            st.write(r.get("text", "")[:600])
            else:
                st.error("Search failed. Is the API running?")

with tab2:
    st.subheader("Search Similar Clinical Notes")
    st.caption("Searches all clinical notes you have previously analyzed.")

    note_query = st.text_area(
        "Describe the patient profile you are looking for",
        height=120,
        placeholder="e.g. elderly male with lung cancer and neurological symptoms...",
        key="note_query"
    )

    n_notes = st.slider("Number of results", 1, 5, 3, key="n_notes")

    if st.button("Search Notes"):
        if not note_query.strip():
            st.warning("Please enter a search query.")
        else:
            with st.spinner("Searching vector database..."):
                response = requests.post(
                    "http://127.0.0.1:8000/search/notes",
                    json={"query": note_query, "n_results": n_notes}
                )
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                if not results:
                    st.info("No notes found yet. Analyze some clinical notes first.")
                else:
                    st.success(f"Found {len(results)} similar notes.")
                    for i, r in enumerate(results):
                        similarity = round((1 - r.get("distance", 1)) * 100, 1)
                        with st.expander(f"Result {i+1} — Similarity: {similarity}%"):
                            st.markdown("**Summary:**")
                            st.write(r.get("summary", "No summary available"))
                            st.markdown("**Original Note Preview:**")
                            st.write(r.get("text", "")[:300])
            else:
                st.error("Search failed. Is the API running?")