"""Ticket 3 local view: your job pipeline on localhost.

Run with:  python -m streamlit run app/view.py
Then open: http://localhost:8501
"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from app.models import Listing
from app.tracker import db

LISTINGS_JSON = Path(__file__).resolve().parent.parent / "data" / "listings.json"
TABLE_COLUMNS = ["id", "status", "company", "title", "work_location", "clearance",
                 "location", "posted_date", "last_updated", "notes", "url"]

st.set_page_config(page_title="Job Pipeline", layout="wide")
st.title("Job Pipeline Tracker")
st.caption("Local only. This tool never submits anything. You review and apply yourself.")

conn = db.connect()

# ---------- Sidebar: add listings ----------
with st.sidebar:
    st.header("Add listings")
    if st.button("Import latest aggregator results"):
        if LISTINGS_JSON.exists():
            listings = [Listing(**item) for item in json.loads(LISTINGS_JSON.read_text())]
            added = db.save_listings(conn, listings)
            st.success(f"Added {added} new listing(s). Existing ones kept their status.")
        else:
            st.error("No results yet. Run: python -m app.aggregate")

    with st.form("add_manual", clear_on_submit=True):
        st.subheader("Add one by hand")
        title = st.text_input("Job title")
        company = st.text_input("Company")
        url = st.text_input("Posting URL")
        location = st.text_input("Location")
        if st.form_submit_button("Add listing"):
            if not (title and company and url):
                st.error("Title, company, and URL are required.")
            elif not url.strip().lower().startswith(("http://", "https://")):
                st.error("The URL must start with http:// or https://")
            elif db.add_manual(conn, title, company, url, location):
                st.success("Added.")
            else:
                st.warning("That URL is already in your tracker.")

rows = db.all_listings(conn)
if not rows:
    st.info("No listings yet. Use the sidebar to import results or add one by hand.")
    st.stop()
df = pd.DataFrame(rows)

# ---------- Pipeline counts ----------
for column, status in zip(st.columns(len(db.STATUSES)), db.STATUSES):
    column.metric(status, int((df["status"] == status).sum()))

# ---------- Filter + sort ----------
st.subheader("Pipeline")
f1, f2, f3, f4 = st.columns([2, 2, 2, 3])
status_filter = f1.multiselect("Status", db.STATUSES, default=db.STATUSES)
location_filter = f2.multiselect("Work location", sorted(df["work_location"].dropna().unique()))
sort_by = f3.selectbox("Sort by", ["last_updated", "date_added", "posted_date", "company", "title", "status"])
search = f4.text_input("Search title or company")

view = df[df["status"].isin(status_filter)]
if location_filter:
    view = view[view["work_location"].isin(location_filter)]
if search:
    view = view[view["title"].str.contains(search, case=False, regex=False)
                | view["company"].str.contains(search, case=False, regex=False)]
alphabetical = sort_by in ("company", "title", "status")
view = view.sort_values(sort_by, ascending=alphabetical, na_position="last")

st.dataframe(view[TABLE_COLUMNS], hide_index=True, width="stretch",
             column_config={"url": st.column_config.LinkColumn("posting")})
st.caption(f"Showing {len(view)} of {len(df)} listings")

# ---------- Update one listing ----------
st.subheader("Update a listing")
options = {f"#{r['id']}  {r['company']} | {r['title']}  ({r['status']})": r for r in rows}
picked = options[st.selectbox("Listing", list(options))]
with st.form("update_listing"):
    new_status = st.selectbox("Status", db.STATUSES, index=db.STATUSES.index(picked["status"]))
    notes = st.text_area("Notes", value=picked["notes"] or "")
    if st.form_submit_button("Save changes"):
        db.update_listing(conn, picked["id"], new_status, notes)
        st.rerun()
