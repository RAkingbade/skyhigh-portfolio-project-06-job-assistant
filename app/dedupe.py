"""Removes listings that appear more than once (same company + same title)."""
import re


def _normalize(text):
    """'Oddball, Inc.' -> 'oddballinc' so small spelling differences still match."""
    return re.sub(r"[^a-z0-9]", "", text.lower())


def dedupe(listings):
    """Keep the first copy of each job. If the same job is posted in other cities,
    merge those cities into the first copy's location instead of keeping extra rows.
    Company sources run before RSS, so the company's own posting is the copy we keep."""
    seen = {}
    for listing in listings:
        key = (_normalize(listing.company), _normalize(listing.title))
        if key not in seen:
            seen[key] = listing
        elif listing.location and listing.location not in seen[key].location:
            seen[key].location += f"; {listing.location}"
    return list(seen.values())
