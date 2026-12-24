
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Aravali Estates Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Aravali Estates | Service Analytics Dashboard")
st.caption("Complaint analysis | November 2025 to October 2026")

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data/processed/complaints_cleaned.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_FILE, dtype=str)

    df["REG_DT"] = pd.to_datetime(
        df["REG_DT"],
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    df["COMP_TYPE"] = df["COMP_TYPE"].str.strip().str.upper()
    df["ZONE"] = df["ZONE"].str.strip().str.upper()
    df["STATUS"] = df["STATUS"].str.strip().str.upper()

    return df.dropna(subset=["REG_DT"])

df = load_data()

st.sidebar.header("Dashboard Filters")

min_date = df["REG_DT"].min().date()
max_date = df["REG_DT"].max().date()

date_range = st.sidebar.date_input(
    "Registration date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

categories = sorted(df["COMP_TYPE"].dropna().unique())
selected_categories = st.sidebar.multiselect(
    "Complaint category",
    categories,
    default=[]
)
zones = sorted(df["ZONE"].dropna().unique())
selected_zones = st.sidebar.multiselect(
    "Area / Zone",
    zones,
    default=[]
)


filtered = df.copy()

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
    filtered = filtered[
        filtered["REG_DT"].dt.date.between(start_date, end_date)
    ]

if selected_categories:
    filtered = filtered[
        filtered["COMP_TYPE"].isin(selected_categories)
    ]

if selected_zones:
    filtered = filtered[
        filtered["ZONE"].isin(selected_zones)
    ]

total = len(filtered)
if total == 0:
    st.warning("No complaints match the selected filters. Adjust the date range, category, or zone selection.")
    st.stop()

open_count = filtered["STATUS"].isin(["OPEN", "IN PROGRESS"]).sum()
closed_count = filtered["STATUS"].isin(["CLOSED", "RESOLVED"]).sum()
zone_count = filtered["ZONE"].nunique()
resolution_rate = (closed_count / total) * 100

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total complaints", f"{total:,}")
col2.metric("Open / In progress", f"{open_count:,}")
col3.metric("Closed / Resolved", f"{closed_count:,}")
col4.metric("Resolution rate", f"{resolution_rate:.1f}%")
col5.metric("Zones covered", zone_count)

st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Complaint volume by zone")
    zone_ranking = (
        filtered.groupby("ZONE")
        .size()
        .reset_index(name="Complaints")
        .sort_values("Complaints", ascending=False)
    )
    st.dataframe(zone_ranking, use_container_width=True, hide_index=True)

with right:
    st.subheader("Daily complaint trend")
    daily = (
        filtered.groupby(filtered["REG_DT"].dt.date)
        .size()
        .reset_index(name="Complaints")
        .rename(columns={"REG_DT": "Date"})
    )
    st.line_chart(daily.set_index("Date"))

st.subheader("Complaint category breakdown")
category_summary = (
    filtered.groupby("COMP_TYPE")
    .size()
    .reset_index(name="Complaints")
    .sort_values("Complaints", ascending=False)
)
st.dataframe(category_summary, use_container_width=True, hide_index=True)

st.caption(
    "Note: Zone ranking currently reflects complaint volume, "
    "not repair delay or SLA performance. Repair-performance analysis "
    "requires confirmation of the resolution date definitions."
)
