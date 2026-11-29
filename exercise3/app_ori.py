from pathlib import Path  # for base_dir
import streamlit as st
import pandas as pd

# add base_dir because app.py in exercise3 file, not in the root file
base_dir = Path(__file__).parent
apps = pd.read_csv(base_dir / "applications.csv")
employers = pd.read_csv(base_dir / "employers.csv")
sectors = pd.read_csv(base_dir / "sectors.csv")
df = (apps.merge(employers[["employer_id", "sector_id"]], on="employer_id")
        .merge(sectors, on="sector_id"))

st.title("Applications Overview")
status = st.selectbox("Status", df["status"].unique())
filtered = df[df["status"] == status]

st.metric("Total applications", len(filtered))
st.dataframe(filtered)

