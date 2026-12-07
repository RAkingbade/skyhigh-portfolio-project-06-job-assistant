"""Turns tailoring results into Markdown files a human can read and edit."""
from datetime import date


def resume_markdown(result, resume, contact):
    contact_line = " | ".join(contact.get(k) for k in ("location", "phone", "email", "linkedin", "github")
                              if contact.get(k))
    lines = [f"# {resume['name']} | {resume['credentials']}", contact_line, "",
             "## Professional Summary", result["summary"], "",
             "## Technical Skills", ", ".join(result["skills"]), "",
             "## Projects"]
    for project in result["projects"]:
        lines += ["", f"### {project['name']} | {project['repo']}"]
        lines += [f"- {b['text']}" for b in project["bullets"]]
    lines += ["", "## Professional Experience"]
    for job in result["experience"]:
        lines += ["", f"### {job['title']} | {job['company']} | {job['location']} | {job['dates']}"]
        lines += [f"- {b['text']}" for b in job["bullets"]]
    lines += ["", "## Education"]
    lines += [f"{e['degree']}, {e['school']}, {e['location']} ({e['year']})" for e in resume["education"]]
    lines += ["", "## Certifications"]
    lines += [f"- {c}" for c in resume.get("certifications", [])]
    return "\n".join(lines) + "\n"


def _pct(score):
    return "n/a" if score is None else f"{score}%"


def _status(result, score_after, target):
    if score_after is None:
        return "No known keywords found. Consider adding this posting's skills to config/keywords.yaml."
    if score_after >= target:
        return "Meets target."
    blockers = [g["keyword"] for g in result["skill_gaps"]]
    blockers += [t for g in result["word_gaps"] for t in g["terms"]]
    return f"Below target. It can't be raised honestly without: {', '.join(blockers) or 'see gaps below'}."


def report_markdown(result, score_after, target):
    listing = result["listing"]
    lines = [f"# Tailoring Report: {listing.title} at {listing.company}", "",
             "> DRAFT FOR HUMAN REVIEW. Nothing has been submitted anywhere. Read every line before using it.", "",
             f"- **Listing:** {listing.url}",
             f"- **Location:** {listing.location}",
             f"- **Generated:** {date.today().isoformat()}",
             f"- **Match score:** {_pct(result['score_before'])} untailored → {_pct(score_after)} tailored (target {target}%)",
             f"- **Status:** {_status(result, score_after, target)}",
             "", "## Top bullet suggestions", ""]
    for number, s in enumerate(result["suggestions"], 1):
        lines += [f"{number}. {s['text']}",
                  f"   - From: {s['source']}",
                  f"   - Matches: {', '.join(s['matches'])}",
                  f"   - Posting says: \"{s['quote']}\""]
    if not result["suggestions"]:
        lines.append("No bullets matched this posting's keywords.")

    lines += ["", "## Keyword gap", "", "### Skills the posting asks for that are not on your resume", ""]
    lines += [f"- **{g['keyword']}**: \"{g['quote']}\"" for g in result["skill_gaps"]] or ["- None"]
    lines += ["", "### Words the posting uses that your resume does not", "",
              "You have these skills but not these exact words. Add a word only if it truly describes your work.", ""]
    lines += [f"- **{g['keyword']}**: {', '.join(g['terms'])}" for g in result["word_gaps"]] or ["- None"]

    lines += ["", "## All keywords found in the posting", ""]
    for name, data in sorted(result["asked"].items(), key=lambda kv: -kv[1]["weight"]):
        lines.append(f"- {name} (weight {data['weight']}): {', '.join(data['terms'])}")
    return "\n".join(lines) + "\n"
