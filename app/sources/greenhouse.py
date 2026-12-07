"""Reads jobs from a company's Greenhouse public job board API."""
from app.models import Listing
from app.sources.common import clean_html, get_json, iso_date

API = "https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"


def fetch(board):
    data = get_json(API.format(board=board))
    listings = []
    for job in data.get("jobs", []):
        listings.append(Listing(
            title=job.get("title", "").strip(),
            company=job.get("company_name") or board,
            location=(job.get("location") or {}).get("name", ""),
            url=job.get("absolute_url", ""),
            description=clean_html(job.get("content", "")),
            posted_date=iso_date(job.get("first_published") or job.get("updated_at")),
            source=f"greenhouse:{board}",
        ))
    return listings
