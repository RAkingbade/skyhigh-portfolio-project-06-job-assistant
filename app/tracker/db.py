"""Local SQLite storage for the job pipeline (Tickets 3 and 4).

One file on disk (data/tracker.db). No hosted database, no always-on server.
"""
import sqlite3
from datetime import date
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "tracker.db"
STATUSES = ["Saved", "Packet Ready", "Reviewed", "Applied", "Interviewing", "Rejected", "Offer", "Skipped"]

# Human decisions recorded after reading a review packet (Ticket 4)
DECISIONS = {"reviewed": "Reviewed", "sent": "Applied", "skip": "Skipped"}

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
    last_seen     TEXT,
    packet_path   TEXT,
    applied_date  TEXT
);
"""

# Columns added after the first version. Older databases get them added automatically.
ADDED_COLUMNS = {"packet_path": "TEXT", "applied_date": "TEXT"}


def _migrate(conn):
    """Add any missing columns to an existing database without touching its data."""
    existing = {row["name"] for row in conn.execute("PRAGMA table_info(listings)")}
    for column, kind in ADDED_COLUMNS.items():
        if column not in existing:
            # Safe to build this string: column names come from the constant above, never from user input.
            conn.execute(f"ALTER TABLE listings ADD COLUMN {column} {kind}")
    conn.commit()


def connect(path=DB_PATH):
    """Open the database (creating or upgrading it if needed)."""
    path.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    _migrate(conn)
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


def set_packet(conn, listing_id, packet_path):
    """Remember where a listing's review packet is. Moves early-stage listings to 'Packet Ready'
    but never moves a listing backwards (an Applied job stays Applied)."""
    conn.execute(
        """UPDATE listings
           SET packet_path = ?, last_updated = ?,
               status = CASE WHEN status IN ('Saved', 'Packet Ready') THEN 'Packet Ready' ELSE status END
           WHERE id = ?""",
        (packet_path, date.today().isoformat(), listing_id),
    )
    conn.commit()


def record_decision(conn, listing_id, decision):
    """Record the human's decision after reading the packet: reviewed, sent, or skip."""
    if decision not in DECISIONS:
        raise ValueError(f"Unknown decision: {decision}")
    today = date.today().isoformat()
    applied_date = today if decision == "sent" else None
    conn.execute(
        """UPDATE listings
           SET status = ?, last_updated = ?, applied_date = COALESCE(?, applied_date)
           WHERE id = ?""",
        (DECISIONS[decision], today, applied_date, listing_id),
    )
    conn.commit()


def all_listings(conn):
    return [dict(row) for row in conn.execute("SELECT * FROM listings ORDER BY id DESC")]
