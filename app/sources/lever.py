"""Reads jobs from a company's Lever public postings API."""
from app.models import Listing
from app.sources.common import clean_html, get_json, iso_date

API = "https://api.lever.co/v0/postings/{company}?mode=json"


def fetch(company):
    data = get_json(API.format(company=company))
    listings = []
    for job in data:
        sections = " ".join(f"{s.get('text', '')} {s.get('content', '')}" for s in job.get("lists", []))
        description = clean_html(f"{job.get('descriptionPlain', '')} {sections} {job.get('additionalPlain', '')}")
        location = (job.get("categories") or {}).get("location", "")
        if job.get("workplaceType"):
            location = f"{location} ({job['workplaceType']})".strip()
        listings.append(Listing(
            title=job.get("text", "").strip(),
            company=company,
            location=location,
            url=job.get("hostedUrl", ""),
            description=description,
            posted_date=iso_date(job.get("createdAt")),
            source=f"lever:{company}",
        ))
    return listings
