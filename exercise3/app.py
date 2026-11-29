from pathlib import Path  # for base_dir

import streamlit as st
import pandas as pd


# --------------------------------------------------
# Load and prepare data
# --------------------------------------------------

# (4. improve the data loads)
@st.cache_data
def load_data():

    # add base_dir because app.py in exercise3 file, not in the root file
    base_dir = Path(__file__).parent
    apps = pd.read_csv(base_dir / "applications.csv")
    employers = pd.read_csv(base_dir / "employers.csv")
    sectors = pd.read_csv(base_dir / "sectors.csv")

    # Join applications with employers and sectors (Original)
    df = (
        apps.merge(
            employers[["employer_id", "sector_id"]],
            on="employer_id",
            # preserves all application records from apps, even if employer or sector information is missing
            how="left"
        )
        .merge(
            sectors,
            on="sector_id",
            how="left"
        )
    )

    # Convert submitted_date into datetime format
    df["submitted_date"] = pd.to_datetime(
        df["submitted_date"],
        errors="coerce"
    )

    # Extract application month
    df["month"] = df["submitted_date"].dt.to_period("M").astype("string")

    return df


# Load the data
df = load_data()


# --------------------------------------------------
# Application Overview
# --------------------------------------------------

# Original
st.title("Applications Overview")

st.write("View and filter applications by status and sector.")


# --------------------------------------------------
# Status Filter
# --------------------------------------------------

# .dropna() excludes missing statuses from the dropdown options. It does not remove those records from the original df
status_options = sorted(
    df["status"].dropna().astype(str).unique().tolist()
)

if not status_options:
    st.warning("No application statuses are available.")
    st.stop()

status = st.selectbox(
    "Select Application Status",
    status_options
)


# ----------------------------------------------------------------
# Sector Filter (2. Add a filter to select one or more sectors)
# ----------------------------------------------------------------

# excludes missing sector names from the sector selection options
#sector_options = sorted(
#    df["sector_name"].dropna().astype(str).unique().tolist()
#)

# Replace missing sector names with a label
df["sector_name"] = (
    df["sector_name"]
    .replace(r"^\s*$", pd.NA, regex=True)
    .fillna("Unknown Sector")
)

sector_options = sorted(df["sector_name"].unique().tolist())

selected_sectors = st.multiselect(
    "Select Sector(s)",
    options=sector_options,
    default=sector_options
)


# --------------------------------------------------
# Filter Applications
# --------------------------------------------------

filtered = df[
    # add first line for unknown sector
    (df["status"].notna()) & 
    (df["status"].astype("string") == status) &
    (df["sector_name"].isin(selected_sectors))
]


# --------------------------------------------------
# Total Applications
# --------------------------------------------------

# Original
st.metric(
    "Total Applications",
    len(filtered)
)


# ------------------------------------------------------------------------
# Applications by Month (3. Add a bar chart of applications by month)
# ------------------------------------------------------------------------

st.subheader("Applications by Month")

# excludes records with missing submission months from the monthly chart because they cannot be grouped into a valid month
monthly_applications = (
    filtered.dropna(subset=["month"])
    .groupby("month")
    .size()
    .sort_index()
)

if not monthly_applications.empty:
    st.bar_chart(monthly_applications)
else:
    st.info("No application data available for the selected filters.")


# --------------------------------------------------
# Application Records
# --------------------------------------------------

st.subheader("Application Records")

st.dataframe(
    filtered,
    use_container_width=True
)
