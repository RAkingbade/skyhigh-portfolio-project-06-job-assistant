"""Reads jobs from a company's Ashby public job posting API."""
from app.models import Listing
from app.sources.common import clean_html, get_json, iso_date

API = "https://api.ashbyhq.com/posting-api/job-board/{board}"


def fetch(board):
    data = get_json(API.format(board=board))
    listings = []
    for job in data.get("jobs", []):
        if job.get("isListed") is False:
            continue
        location = job.get("location") or ""
        if job.get("isRemote") and "remote" not in location.lower():
            location = f"{location} (Remote)".strip()
        listings.append(Listing(
            title=job.get("title", "").strip(),
            company=board,
            location=location,
            url=job.get("jobUrl") or job.get("applyUrl", ""),
            description=job.get("descriptionPlain") or clean_html(job.get("descriptionHtml", "")),
            posted_date=iso_date(job.get("publishedAt")),
            source=f"ashby:{board}",
        ))
    return listings
