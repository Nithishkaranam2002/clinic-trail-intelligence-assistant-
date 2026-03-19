import streamlit as st
import requests
import json
import os

st.title("Trial Search by Patient Profile")
st.write("Enter a patient profile and find matching real cancer trials automatically.")

SAMPLE_PROFILE = """65-year-old male. Confirmed advanced NSCLC Stage IV.
EGFR mutation positive. No prior immunotherapy. ECOG status 1.
Adequate organ function. No autoimmune disease."""

if st.button("Load Sample Profile"):
    st.session_state["profile"] = SAMPLE_PROFILE

profile = st.text_area(
    "Enter patient profile",
    value=st.session_state.get("profile", ""),
    height=180,
    placeholder="Age, diagnosis, history, medications, performance status..."
)

st.markdown("---")
st.subheader("Search Options")

col1, col2 = st.columns(2)
with col1:
    search_real = st.checkbox("Search real ClinicalTrials.gov data", value=True)
with col2:
    search_vector = st.checkbox("Search processed trials (ChromaDB)", value=True)

if st.button("Find Matching Trials"):
    if not profile.strip():
        st.warning("Please enter a patient profile.")
    else:
        if search_real:
            st.markdown("### Real Cancer Trials from ClinicalTrials.gov")
            trials_path = "data/sample_trial_docs/trials.json"
            if os.path.exists(trials_path):
                with open(trials_path) as f:
                    trials = json.load(f)

                with st.spinner("Matching against real cancer trials..."):
                    matched = []
                    for trial in trials[:10]:
                        if not trial.get("eligibility"):
                            continue
                        try:
                            response = requests.post(
                                "http://127.0.0.1:8000/recruitment/match",
                                json={
                                    "trial_text": trial["eligibility"][:1000],
                                    "note_text": profile
                                }
                            )
                            if response.status_code == 200:
                                result = response.json()["result"]
                                if "Likely Eligible" in result and "Not" not in result:
                                    matched.append({
                                        "title": trial["title"],
                                        "nct_id": trial["nct_id"],
                                        "decision": "✅ Likely Eligible",
                                        "result": result
                                    })
                                elif "Needs Manual Review" in result:
                                    matched.append({
                                        "title": trial["title"],
                                        "nct_id": trial["nct_id"],
                                        "decision": "⚠️ Needs Review",
                                        "result": result
                                    })
                        except Exception:
                            continue

                if matched:
                    st.success(f"Found {len(matched)} potentially matching trials.")
                    for m in matched:
                        with st.expander(f"{m['decision']} — {m['title'][:80]}"):
                            st.caption(f"NCT ID: {m['nct_id']}")
                            st.markdown(m["result"])
                else:
                    st.info("No matching trials found from ClinicalTrials.gov data.")
            else:
                st.warning("No trial data found. Run: python scripts/ingest_trials.py")

        if search_vector:
            st.markdown("### Similar Trials from Vector Database (ChromaDB)")
            with st.spinner("Searching ChromaDB..."):
                try:
                    response = requests.post(
                        "http://127.0.0.1:8000/search/trials",
                        json={"query": profile, "n_results": 3}
                    )
                    if response.status_code == 200:
                        data = response.json()
                        results = data.get("results", [])
                        if not results:
                            st.info("No trials in vector database yet. Process some trials on the Trial Document Summary page first.")
                        else:
                            st.success(f"Found {len(results)} similar trials in vector database.")
                            for i, r in enumerate(results):
                                similarity = round((1 - r.get("distance", 1)) * 100, 1)
                                with st.expander(f"Result {i+1} — Similarity: {similarity}%"):
                                    st.write(r.get("text", "")[:500])
                    else:
                        st.error("Vector search failed.")
                except Exception as e:
                    st.error(f"Vector search error: {str(e)}")