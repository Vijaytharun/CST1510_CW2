"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()
full_df = df.copy()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c not in ("row_id", "updated")]
category = st.sidebar.selectbox("Group by (text column)", text_columns)
chart_type = st.sidebar.radio("Chart type", ["Bar", "Line"])
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])
search = st.sidebar.text_input(f"Search {category}")
if search:
    df = df[df[category].astype(str).str.contains(search, case=False)]

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

min_value = st.sidebar.slider(f"Minimum {value}", 0, max(int(df[value].max()), 1), 0)
df = df[df[value] >= min_value]

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

top_n = st.sidebar.slider("Show top N rows", 1, max(len(df), 2), min(10, len(df)))
df = df.sort_values(value, ascending=False).head(top_n)

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
if chart_type == "Bar":
    right.bar_chart(df.groupby(category)[value].mean())
else:
    right.line_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))

st.subheader("Compare countries")
picked = st.multiselect(f"Pick 2 to 5 {category} values to compare", sorted(full_df[category].dropna().unique()), max_selections=5)
if len(picked) < 2:
    st.info("Pick at least 2 to compare.")
else:
    compare = full_df[full_df[category].isin(picked)].set_index(category)[value]
    st.bar_chart(compare)   

st.download_button("Download this table as CSV", df.to_csv(index=False), "dashboard_data.csv")