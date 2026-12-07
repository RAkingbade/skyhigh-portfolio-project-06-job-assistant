"""Reads jobs from an RSS feed (We Work Remotely format: 'Company: Job Title')."""
from defusedxml import ElementTree

from app.models import Listing
from app.sources.common import clean_html, get_bytes, iso_date


def fetch(name, url):
    root = ElementTree.fromstring(get_bytes(url))
    listings = []
    for item in root.iter("item"):
        raw_title = item.findtext("title", default="")
        company, _, title = raw_title.partition(": ")
        if not title:                      # feed didn't use "Company: Title" format
            company, title = name, raw_title
        listings.append(Listing(
            title=title.strip(),
            company=company.strip(),
            location=item.findtext("region", default="").strip(),
            url=item.findtext("link", default="").strip(),
            description=clean_html(item.findtext("description", default="")),
            posted_date=iso_date(item.findtext("pubDate")),
            source=f"rss:{name}",
        ))
    return listings
