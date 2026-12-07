"""Ticket 1 entry point: pull listings from every configured source, normalize them,
remove duplicates, filter to the role profile, and save the results locally.

Run with:  python -m app.aggregate
"""
import json
import logging
from pathlib import Path

import yaml

from app import dedupe, filters
from app.sources import ashby, greenhouse, lever, rss

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
OUTPUT = ROOT / "data" / "listings.json"

READERS = {"greenhouse": greenhouse.fetch, "lever": lever.fetch, "ashby": ashby.fetch}

log = logging.getLogger("aggregate")


def load_yaml(name):
    with open(CONFIG_DIR / name) as f:
        return yaml.safe_load(f) or {}


def run_source(label, reader, *args):
    """Run one source. If it fails for ANY reason, log it and move on. One dead source never stops the run."""
    try:
        found = reader(*args)
        log.info("  %-30s %5d listings", label, len(found))
        return found, None
    except Exception as error:
        log.warning("  %-30s SKIPPED (%s)", label, error)
        return [], label


def collect(sources):
    """Visit every source in sources.yaml. Company boards first, RSS last."""
    listings, dead = [], []
    for kind, reader in READERS.items():
        for board in sources.get(kind) or []:
            found, failed = run_source(f"{kind}:{board}", reader, board)
            listings.extend(found)
            if failed:
                dead.append(failed)
    for feed in sources.get("rss") or []:
        found, failed = run_source(f"rss:{feed['name']}", rss.fetch, feed["name"], feed["url"])
        listings.extend(found)
        if failed:
            dead.append(failed)
    return listings, dead


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    sources = load_yaml("sources.yaml")
    profile = load_yaml("role_profile.yaml")

    log.info("Pulling listings...")
    raw, dead = collect(sources)
    unique = dedupe.dedupe(raw)
    kept = filters.apply(unique, profile)

    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps([listing.to_dict() for listing in kept], indent=2))

    log.info("\nSummary")
    log.info("  Pulled:       %d", len(raw))
    log.info("  After dedupe: %d", len(unique))
    log.info("  Kept:         %d  (saved to %s)", len(kept), OUTPUT.relative_to(ROOT))
    log.info("  Dead sources: %s", ", ".join(dead) or "none")
    log.info("\nKept listings")
    for job in kept:
        years = "?" if job.min_years is None else job.min_years
        log.info("  [%-9s] [%-15s] %2s yrs | %s | %s | %s",
                 job.work_location, job.clearance, years, job.company, job.title, job.location)


if __name__ == "__main__":
    main()
