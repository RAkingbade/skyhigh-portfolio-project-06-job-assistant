"""Local SQLite storage for the job pipeline (Ticket 3).

One file on disk (data/tracker.db). No hosted database, no always-on server.
"""
import sqlite3
from datetime import date
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "tracker.db"
STATUSES = ["Saved", "Applied", "Interviewing", "Rejected", "Offer"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS listings (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    url           TEXT UNIQUE NOT NULL,
    title         TEXT NOT NULL,
    company       TEXT NOT NULL,
    location      TEXT,
    description   TEXT,
    posted_date   TEXT,
    source        TEXT,
    work_location TEXT,
    clearance     TEXT,
    min_years     INTEGER,
    status        TEXT NOT NULL DEFAULT 'Saved',
    notes         TEXT DEFAULT '',
    date_added    TEXT NOT NULL,
    last_updated  TEXT NOT NULL,
    last_seen     TEXT
);
"""


def connect(path=DB_PATH):
    """Open the database (creating the file and table the first time)."""
    path.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def save_listings(conn, listings):
    """Add new listings as 'Saved'. Listings already in the tracker keep their status;
    only last_seen is refreshed, so you can tell when a posting stops appearing."""
    today = date.today().isoformat()
    added = 0
    for job in listings:
        existing = conn.execute("SELECT id FROM listings WHERE url = ?", (job.url,)).fetchone()
        if existing:
            conn.execute("UPDATE listings SET last_seen = ? WHERE id = ?", (today, existing["id"]))
            continue
        conn.execute(
            """INSERT INTO listings (url, title, company, location, description, posted_date, source,
                                     work_location, clearance, min_years, date_added, last_updated, last_seen)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (job.url, job.title, job.company, job.location, job.description, job.posted_date, job.source,
             job.work_location, job.clearance, job.min_years, today, today, today),
        )
        added += 1
    conn.commit()
    return added


def add_manual(conn, title, company, url, location=""):
    """Add one listing typed in by hand. Returns False if that URL is already tracked."""
    today = date.today().isoformat()
    try:
        conn.execute(
            """INSERT INTO listings (url, title, company, location, source, date_added, last_updated)
               VALUES (?, ?, ?, ?, 'manual', ?, ?)""",
            (url.strip(), title.strip(), company.strip(), location.strip(), today, today),
        )
    except sqlite3.IntegrityError:
        return False
    conn.commit()
    return True


def update_listing(conn, listing_id, status, notes):
    """Change a listing's status and notes."""
    if status not in STATUSES:
        raise ValueError(f"Unknown status: {status}")
    conn.execute(
        "UPDATE listings SET status = ?, notes = ?, last_updated = ? WHERE id = ?",
        (status, notes, date.today().isoformat(), listing_id),
    )
    conn.commit()


def all_listings(conn):
    return [dict(row) for row in conn.execute("SELECT * FROM listings ORDER BY id DESC")]
