import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)
    
# filter: keep rows where a number column is at least a chosen value
number_columns = [c for c in df.select_dtypes("number").columns if c not in ("row_id", "id")]
if number_columns and not df.empty:
    filter_column = st.selectbox("Filter on number column", number_columns)
    values = df[filter_column].dropna()
    if not values.empty and values.min() < values.max():
        minimum = st.slider(
            f"Show rows where {filter_column} is at least",
            float(values.min()),
            float(values.max()),
            float(values.min()),
        )
        df = df[df[filter_column] >= minimum]
# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
st.dataframe(df, hide_index=True)