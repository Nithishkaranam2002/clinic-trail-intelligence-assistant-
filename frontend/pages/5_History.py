import streamlit as st
import json
import os
import pandas as pd

st.title("Session History")
st.write("Audit trail of all queries made in this session.")

HISTORY_FILE = "data/outputs/history.json"

if os.path.exists(HISTORY_FILE):
    with open(HISTORY_FILE) as f:
        history = json.load(f)
    if history:
        df = pd.DataFrame(history)
        df = df[["timestamp", "feature", "input"]]
        df.columns = ["Time", "Feature", "Input Preview"]
        st.dataframe(df[::-1], use_container_width=True)
    else:
        st.info("No history yet. Use the app to generate some results.")
else:
    st.info("No history yet. Use the app to generate some results.")