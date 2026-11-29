"""OPAN 3257 Group 5 — Track D dashboard.

Uses Pattern A from the course deployment guide: SQL-aggregated CSVs exported
from the team's Google Colab notebook.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Group 5 | Delivery Operations", layout="wide")

DATA_DIR = Path(__file__).resolve().parent / "data"


@st.cache_data
def load_table(filename):
    file_path = DATA_DIR / filename
    if not file_path.is_file():
        st.error(f"Missing data file: data/{filename}. Upload the CSV to the GitHub data folder.")
        st.stop()
    return pd.read_csv(file_path)


overview = load_table("dashboard_overview.csv")
services = load_table("dashboard_service_levels.csv")
depots = load_table("dashboard_depots.csv")
routes = load_table("dashboard_routes.csv")

st.title("Last-Mile Delivery Performance")
st.caption("OPAN 3257 · Group 5 · Track D · Synthetic Washington-area delivery data, March 2026")
st.write("A focused look at first-attempt failures and planned versus actual route completion.")

# Headline metrics come from the SQL results in the submitted Colab notebook.
kpis = overview.iloc[0]
c1, c2, c3 = st.columns(3)
c1.metric("First delivery attempts", f"{int(kpis['first_attempts']):,}")
c2.metric("First-attempt failure rate", f"{float(kpis['failure_rate_pct']):.2f}%")
c3.metric("Follow-up delivery attempts", f"{int(kpis['followup_attempts']):,}")

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("1. Failure rate by service level")
    st.bar_chart(services, x="service_level", y="failure_rate_pct")
    st.caption("Percent of first attempts that failed. Same-day service has the highest rate.")
with right:
    st.subheader("2. Failure rate by depot")
    st.bar_chart(depots, x="depot_name", y="failure_rate_pct")
    st.caption("Each package is assigned to the depot of its original route.")

st.subheader("3. Routes completed after the planned end time")
st.bar_chart(routes, x="depot_name", y="late_route_pct")
st.caption("This measures route completion relative to the route plan, NOT package delivery-window lateness. Routes without an actual end timestamp are excluded from the rate denominator.")

st.header("Recommendations for the COO")
st.markdown(
    """
1. **Test earlier availability notifications for same-day deliveries.** Same-day parcels had a higher initial failure rate than standard parcels. Evaluate an opt-in reminder pilot before changing operations broadly.
2. **Review processes at high-failure depots.** Tysons Fairfax Center and Alexandria Eisenhower had the highest observed first-attempt failure rates. Check customer mix and operational practices before assuming a depot is the cause.
3. **Review route schedules where completion often exceeds the plan.** Alexandria Eisenhower had the highest measured rate of late route completions. Investigate scheduling assumptions, staffing, and planned end times; these route metrics are not package promise-window metrics.
"""
)

st.caption("Source: OPAN 3257 Track D synthetic last-mile delivery dataset (Mar 2026), generated for Georgetown University, McDonough School of Business, Fall 2026. All metrics are based on the corresponding SQL queries in the Colab notebook.")
