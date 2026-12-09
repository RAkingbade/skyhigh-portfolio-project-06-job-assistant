"""Ticket 4: builds a review packet for one tracked listing.

The packet is a DRAFT for a human. This module never submits, emails, or uploads
anything. It only writes files to output/packets/ on this computer.
"""
import re
from datetime import date
from pathlib import Path

from app.models import Listing
from app.review.docx_resume import write_resume_docx

ROOT = Path(__file__).resolve().parent.parent.parent
PACKETS_DIR = ROOT / "output" / "packets"
TEXT_FIELDS = ("title", "company", "location", "url", "description", "source")
OTHER_FIELDS = ("posted_date", "work_location", "clearance", "min_years")


def listing_from_row(row):
    """Turn a tracker row back into a Listing (hand-added rows may have empty fields)."""
    values = {f: row.get(f) or "" for f in TEXT_FIELDS}
    values.update({f: row.get(f) for f in OTHER_FIELDS})
    return Listing(**values)


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")[:40]


def _pct(score):
    return "n/a" if score is None else f"{score}%"


def build_packet(row, result, resume_md, report_md, score_after, resume, contact):
    """Write the packet folder and return its path."""
    folder = PACKETS_DIR / f"{row['id']:03d}-{_slug(row['company'])}-{_slug(row['title'])}"
    folder.mkdir(parents=True, exist_ok=True)

    docx_name = f"DRAFT-{resume['name'].replace(' ', '_')}_Resume.docx"
    write_resume_docx(result, resume, contact, folder / docx_name)
    (folder / "resume.md").write_text(resume_md)
    (folder / "tailoring_report.md").write_text(report_md)
    (folder / "PACKET.md").write_text(_packet_markdown(result, score_after, docx_name))
    return folder


def _packet_markdown(result, score_after, docx_name):
    job = result["listing"]
    lines = [
        "# ⚠️ DRAFT: REVIEW BEFORE SENDING",
        "",
        "> This packet was prepared by a tool. **Nothing has been submitted anywhere.**",
        "> A human must read it, fix anything that's wrong, and apply on the company's own site.",
        "",
        f"## {job.title} at {job.company}",
        "",
        f"- **Posting:** {job.url}",
        f"- **Location:** {job.location or 'not listed'} ({job.work_location or 'not tagged'})",
        f"- **Clearance:** {job.clearance or 'not checked'}",
        f"- **Posted:** {job.posted_date or 'unknown'}",
        f"- **Match score:** {_pct(result.get('score_before'))} untailored → {_pct(score_after)} tailored",
        "",
        "## Files in this packet",
        "",
        f"- `{docx_name}`: tailored resume (Word). **Remove DRAFT from the name only after you've reviewed it.**",
        "- `resume.md`: the same resume as plain text",
        "- `tailoring_report.md`: full keyword report",
        "",
        "## Top tailored bullets",
        "",
    ]
    for number, s in enumerate(result["suggestions"], 1):
        lines += [f"{number}. {s['text']}", f"   - Answers: \"{s['quote']}\""]
    if not result["suggestions"]:
        lines.append("No bullets matched this posting's keywords.")

    lines += ["", "## Keyword gap", ""]
    lines += [f"- **Missing skill:** {g['keyword']}" for g in result["skill_gaps"]]
    lines += [f"- **Missing word:** {t} ({g['keyword']})" for g in result["word_gaps"] for t in g["terms"]]
    if not (result["skill_gaps"] or result["word_gaps"]):
        lines.append("- None")

    lines += [
        "",
        "## Before you send: human checklist",
        "",
        "- [ ] Every bullet is true and I can talk about it in an interview",
        "- [ ] The summary names the right job title",
        "- [ ] Nothing claims a skill I don't have (check the gap list above)",
        "- [ ] My contact info is correct",
        "- [ ] I removed DRAFT from the file name",
        "- [ ] I am applying on the company's own site, myself",
        "",
        "## Record your decision",
        "",
        "In the tracker (http://localhost:8501), under **Review packet**: *I reviewed it*, "
        "*I sent it myself*, or *Not a fit*.",
        "",
        f"_Generated {date.today().isoformat()}_",
    ]
    return "\n".join(lines) + "\n"
