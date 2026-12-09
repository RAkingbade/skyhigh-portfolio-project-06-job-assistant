"""Ticket 2 entry point: tailor your resume to one saved listing.

  python -m app.tailor --list     number every listing in data/listings.json
  python -m app.tailor 3          tailor listing #3 and write files to output/
"""
import argparse
import json
import logging
import re
from pathlib import Path

import yaml

from app.models import Listing
from app.tailoring import engine, render

ROOT = Path(__file__).resolve().parent.parent
LISTINGS = ROOT / "data" / "listings.json"
OUTPUT_DIR = ROOT / "output"

log = logging.getLogger("tailor")


def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f) or {}


def load_inputs():
    keywords = load_yaml(ROOT / "config" / "keywords.yaml")["keywords"]
    resume = load_yaml(ROOT / "profile" / "base_resume.yaml")
    contact_path = ROOT / "profile" / "contact.yaml"
    if not contact_path.exists():
        log.warning("profile/contact.yaml not found, using example contact info.")
        contact_path = ROOT / "profile" / "contact.example.yaml"
    return keywords, resume, load_yaml(contact_path)


def load_listings():
    if not LISTINGS.exists():
        raise SystemExit("No listings saved yet. Run: python -m app.aggregate")
    return [Listing(**item) for item in json.loads(LISTINGS.read_text())]


def slug(text):
    """'Cloud Support Engineer' -> 'cloud-support-engineer' (safe for folder names)."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:50]


def untailored_markdown(resume, contact):
    """The plain, untailored version of the resume: the fair 'before'."""
    return render.resume_markdown(engine.untailored(resume, resume.get("layout", {})), resume, contact)


def show_list(listings, keywords, resume, contact):
    before_md = untailored_markdown(resume, contact)
    for number, listing in enumerate(listings, 1):
        asked = engine.analyze_posting(f"{listing.title}. {listing.description}", keywords)
        base = engine.match_score(before_md, asked)
        log.info("%3d. [untailored match %4s] %s | %s", number,
                 "n/a" if base is None else f"{base}%", listing.company, listing.title)


def build_tailoring(listing, keywords, resume, contact):
    """Tailor the resume to one listing. Shared by this CLI and the review packet (Ticket 4)."""
    result = engine.tailor(listing, resume, keywords, resume.get("layout", {}))
    resume_md = render.resume_markdown(result, resume, contact)
    result["score_before"] = engine.match_score(untailored_markdown(resume, contact), result["asked"])
    score_after = engine.match_score(resume_md, result["asked"])
    report_md = render.report_markdown(result, score_after, engine.TARGET_SCORE)
    return result, resume_md, report_md, score_after


def tailor_one(number, listings, keywords, resume, contact):
    if not 1 <= number <= len(listings):
        raise SystemExit(f"Pick a number from 1 to {len(listings)}. See: python -m app.tailor --list")
    listing = listings[number - 1]
    result, resume_md, report_md, score_after = build_tailoring(listing, keywords, resume, contact)

    folder = OUTPUT_DIR / f"{number:02d}-{slug(listing.company)}-{slug(listing.title)}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "resume.md").write_text(resume_md)
    (folder / "tailoring_report.md").write_text(report_md)

    log.info("Tailored for: %s at %s", listing.title, listing.company)
    log.info("Match score:  %s%% untailored -> %s%% tailored (target %d%%)",
             result["score_before"], score_after, engine.TARGET_SCORE)
    log.info("Skill gaps:   %s", ", ".join(g["keyword"] for g in result["skill_gaps"]) or "none")
    log.info("Word gaps:    %s", ", ".join(t for g in result["word_gaps"] for t in g["terms"]) or "none")
    log.info("Saved:        %s", folder.relative_to(ROOT))


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="Tailor your resume to one saved job listing.")
    parser.add_argument("number", nargs="?", type=int, help="listing number from --list")
    parser.add_argument("--list", action="store_true", help="show all saved listings with numbers")
    args = parser.parse_args()

    keywords, resume, contact = load_inputs()
    listings = load_listings()
    if args.list or args.number is None:
        show_list(listings, keywords, resume, contact)
    else:
        tailor_one(args.number, listings, keywords, resume, contact)


if __name__ == "__main__":
    main()
