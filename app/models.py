"""The common shape every job listing is converted into, no matter the source."""
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Listing:
    # Required schema (Ticket 1 acceptance criteria)
    title: str
    company: str
    location: str
    url: str
    description: str
    posted_date: Optional[str]   # ISO date like "2026-12-03", or None if the source doesn't say
    source: str                  # e.g. "greenhouse:oddball" or "rss:weworkremotely-devops"

    # Extra tags filled in by filters.py
    work_location: Optional[str] = None   # US-REMOTE, REMOTE?, LOCAL
    clearance: Optional[str] = None       # none, sponsor, unclear, active_required
    min_years: Optional[int] = None

    def to_dict(self) -> dict:
        return asdict(self)
