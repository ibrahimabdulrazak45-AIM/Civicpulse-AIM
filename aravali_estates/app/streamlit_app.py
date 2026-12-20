"""Starter Streamlit dashboard for Aravali Estates."""

import streamlit as st

st.set_page_config(page_title="Aravali Estates Analytics", layout="wide")

st.title("Aravali Estates Maintenance Analytics")
st.caption("Maintenance performance, SLA compliance and traceable evidence")

st.info(
    "The dashboard foundation is ready. No complaint register has been loaded, "
    "so performance figures are not yet available."
)

st.subheader("Planned analysis")
st.markdown(
    """
    - Weekly complaints raised, completed and pending by site
    - Late-repair counts and rates by maintenance zone
    - Monthly SLA performance and traceable breach examples
    - Priority, working-hours and timezone adjustments
    - Separate reporting for common-area complaints and on-hold cases
    """
)
