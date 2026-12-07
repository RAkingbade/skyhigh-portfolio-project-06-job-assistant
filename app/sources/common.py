"""Shared helpers that every source reader uses."""
import html
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

import requests

HEADERS = {"User-Agent": "skyhigh-job-assistant/1.0 (personal, local-only job search tool)"}
TIMEOUT = 20  # seconds to wait before giving up on a source


def get_json(url):
    """Download a URL and return it as JSON. Raises an error if the source is down."""
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def get_bytes(url):
    """Download a URL and return the raw bytes (used for RSS/XML)."""
    response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    return response.content


def clean_html(raw):
    """Turn HTML like '<p>Hello &amp; welcome</p>' into plain text 'Hello & welcome'."""
    if not raw:
        return ""
    text = re.sub(r"<[^>]+>", " ", html.unescape(raw))
    return " ".join(text.split())


def iso_date(value):
    """Convert the different date styles each source uses into 'YYYY-MM-DD'."""
    if value in (None, ""):
        return None
    try:
        if isinstance(value, (int, float)):            # Lever: milliseconds since 1970
            return datetime.fromtimestamp(value / 1000, tz=timezone.utc).date().isoformat()
        if "," in value[:5]:                            # RSS: "Wed, 03 Dec 2026 10:00:00 +0000"
            return parsedate_to_datetime(value).date().isoformat()
        return value[:10]                               # ISO: "2026-12-03T10:00:00Z"
    except (ValueError, TypeError):
        return None
