"""Role, seniority, location, clearance, and experience checks.

The METHODS live here (generic plumbing).
The CHOICES live in config/role_profile.yaml (role-specific).
"""
import re

US_IN_DESCRIPTION = (r"united states|\bu\.s\.|us-based|authorized to work in the u|"
                     r"within the us\b|us only|u\.s\. only|continental us")


def has_any(text, words):
    """True if any word or phrase appears as a whole word in the text (case-insensitive)."""
    text = text.lower()
    return any(re.search(r"(?<!\w)" + re.escape(w.lower()) + r"(?!\w)", text) for w in words)


def title_ok(title, profile):
    """Title must contain a role word and no seniority word."""
    return has_any(title, profile["role_words"]) and not has_any(title, profile["exclude_words"])


def work_location(listing, cfg):
    """Return US-REMOTE, REMOTE? (human should check), LOCAL, or None (skip).
    Remote words are only checked in the location field, never the title
    (fixes the 'Distributed Systems' bug). Country words are checked in both."""
    loc = listing.location.lower()
    if has_any(loc, cfg["non_us_words"]) and not has_any(loc, cfg["us_words"]):
        return None
    if has_any(listing.title, cfg["non_us_words"]):
        return None
    if has_any(loc, cfg["remote_words"]):
        if has_any(loc, cfg["us_words"]) and "americas" not in loc:
            return "US-REMOTE"
        if re.search(US_IN_DESCRIPTION, listing.description.lower()):
            return "US-REMOTE"
        return "REMOTE?"
    if has_any(loc, cfg["local_places"]):
        return "LOCAL"
    return None


def clearance(text):
    """Return none, sponsor, unclear, or active_required. Strongest signals are checked first."""
    t = text.lower()
    if re.search(r"polygraph|\bpoly\b|fully cleared|must (have|possess|hold)[^.]{0,40}(clearance|secret|ts)", t):
        return "active_required"
    if re.search(r"(able|ability|eligible|eligibility) to obtain|obtain and maintain|sponsor\w*[^.]{0,60}clearance", t):
        return "sponsor"
    if re.search(r"(active|current)[^.]{0,40}(secret|clearance|ts/sci)", t):
        return "active_required"
    if re.search(r"\b(clearance|secret|ts/sci)\b", t):
        return "unclear"
    return "none"


def min_years(text):
    """Find 'X years ... experience' phrases and return the LARGEST minimum found.
    Largest, not smallest, so '5-7 years experience; 3 years with AWS' returns 5 (fixes the GRVTY bug)."""
    pattern = r"(\d{1,2})\s*\+?\s*(?:-|–|to)?\s*(?:\d{1,2})?\s*\+?\s*years?[^.]{0,40}experience"
    nums = [int(n) for n in re.findall(pattern, text.lower()) if int(n) <= 15]
    return max(nums) if nums else None


def apply(listings, profile):
    """Tag every listing, and keep only the ones that fit the role profile."""
    allowed = set(profile["clearance"]["accept"]) | set(profile["clearance"].get("review", []))
    kept = []
    for listing in listings:
        if not title_ok(listing.title, profile):
            continue
        listing.work_location = work_location(listing, profile["location"])
        if listing.work_location is None:
            continue
        listing.clearance = clearance(listing.description)
        if listing.clearance not in allowed:
            continue
        listing.min_years = min_years(listing.description)
        if listing.min_years is not None and listing.min_years > profile["max_years"]:
            continue
        kept.append(listing)
    return kept
