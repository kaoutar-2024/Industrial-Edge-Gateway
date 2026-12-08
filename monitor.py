import sqlite3
from pathlib import Path
import streamlit as st
st.set_page_config(page_title="Edge Gateway",layout="wide")
st.title("Industrial Edge Gateway")
st.caption("Local SQLite queue supervision")
@st.fragment(run_every="2s")
def monitor():
    if not Path("queue.db").exists():
        st.info("Start the gateway first.")
        return
    try:
        with sqlite3.connect("file:queue.db?mode=ro",uri=True) as db:
            rows=db.execute("SELECT id,payload FROM queue ORDER BY id LIMIT 100").fetchall()
            count=db.execute("SELECT COUNT(*) FROM queue").fetchone()[0]
        st.metric("Pending messages",count)
        st.dataframe([{"id":i,"payload":p} for i,p in rows])
    except sqlite3.Error as exc:
        st.warning(str(exc))
monitor()
