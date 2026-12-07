"""Tailoring engine: compares one job listing to the base resume and builds a tailored
resume, a match score, bullet suggestions, and a keyword gap report.

Generic plumbing. Role-specific inputs live in config/keywords.yaml and profile/*.yaml.
It never invents experience: every line it outputs comes from profile/base_resume.yaml.
"""
import re

TARGET_SCORE = 85
WORD_ENDINGS = r"(?:s|es|ed|d|ing|ized|ization)?"


def _pattern(term):
    """Match the term as a whole word, ignoring capitals, allowing common endings.
    'container' also matches 'containers' and 'containerized'; 'pipelines' matches 'pipeline'."""
    stem = term[:-1] if len(term) > 4 and term.lower().endswith("s") else term
    return re.compile(r"(?<!\w)" + re.escape(stem) + WORD_ENDINGS + r"(?!\w)", re.IGNORECASE)


def find_terms(text, terms):
    """Return the terms that appear in the text."""
    return [t for t in terms if _pattern(t).search(text)]


def display_term(text, term):
    """Return the term the way the text writes it, e.g. 'github actions' -> 'GitHub Actions'."""
    match = _pattern(term).search(text)
    return match.group(0) if match else term


def mentions(text, terms):
    """How many times the text mentions any of these terms."""
    return sum(len(_pattern(t).findall(text)) for t in terms)


def quote_for(text, terms, width=160):
    """A short piece of the posting that mentions one of the terms.
    Uses a whole sentence when it's short; otherwise the words around the first match."""
    for sentence in re.split(r"(?<=[.!?;])\s+", text):
        if len(sentence) <= width and find_terms(sentence, terms):
            return sentence.strip()
    matches = [m for m in (_pattern(t).search(text) for t in terms) if m]
    if not matches:
        return ""
    first = min(matches, key=lambda m: m.start())
    start, end = max(0, first.start() - 60), min(len(text), first.end() + 90)
    snippet = text[start:end].strip()
    if start > 0:
        snippet = "..." + snippet.split(" ", 1)[-1]
    if end < len(text):
        snippet = snippet.rsplit(" ", 1)[0] + "..."
    return snippet


def analyze_posting(description, keywords):
    """Which keywords does the posting ask for, in which exact words, and how much?
    Weight = number of mentions, capped at 3 so one repeated word can't dominate."""
    asked = {}
    for name, synonyms in keywords.items():
        used = find_terms(description, synonyms)
        if used:
            terms = list(dict.fromkeys(display_term(description, t) for t in used))
            asked[name] = {
                "terms": terms,
                "weight": min(mentions(description, terms), 3),
                "quote": quote_for(description, terms),
            }
    return asked


def _bullets(resume):
    """Every bullet in the resume, with a label saying where it came from."""
    for section in resume["projects"] + resume["experience"]:
        label = section.get("name") or f"{section['title']}, {section['company']}"
        for bullet in section["bullets"]:
            yield label, bullet


def resume_vocabulary(resume):
    """All the words you have actually used. The engine only claims words found here."""
    parts = [b["text"] for _, b in _bullets(resume)]
    parts += resume["skills"] + resume.get("other_tools", [])
    return " | ".join(parts)


def bullet_score(bullet, asked):
    return sum(asked[tag]["weight"] for tag in bullet["tags"] if tag in asked)


def match_score(resume_text, asked):
    """Percent of the posting's keyword weight that appears in the resume, in the posting's own words."""
    total = sum(k["weight"] for k in asked.values())
    if total == 0:
        return None
    found = sum(k["weight"] for k in asked.values() if find_terms(resume_text, k["terms"]))
    return round(100 * found / total)


def _join(items):
    items = list(items)
    if len(items) <= 2:
        return " and ".join(items)
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def _by_weight(names, asked):
    """Sort names so the posting's most important keywords come first (ties keep original order)."""
    return sorted(names, key=lambda n: -asked.get(n, {"weight": 0})["weight"])


def _claimable_terms(skill, asked, vocab):
    """Posting words for this skill that also appear in your own resume (so they're honest to claim)."""
    return [t for t in asked.get(skill, {}).get("terms", []) if find_terms(vocab, [t])]


def build_summary(resume, asked, job_title, vocab):
    strengths = resume.get("strengths", {})
    tech_skills = [s for s in _by_weight(resume["skills"], asked) if s in asked and s not in strengths][:5]
    if not tech_skills:
        tech_skills = [s for s in resume["skills"] if s not in strengths][:3]
    tech_words = [(_claimable_terms(s, asked, vocab) or [s])[0] for s in tech_skills]
    soft = [strengths[n] for n in _by_weight(list(strengths), asked) if n in asked][:2]
    role = f"the {job_title} role" if job_title else "a cloud engineering role"

    text = (f"Entry-level cloud engineer seeking {role}, with hands-on "
            f"project experience in {_join(tech_words)}. "
            f"Brings {resume['years_experience']}+ years in {resume['background']}")
    text += f", with a track record of {_join(soft)}." if soft else "."
    if resume.get("certifications"):
        text += f" {resume['certifications'][0]}."
    return text


def build_skills(resume, asked, vocab):
    """Posting's skills first, written in the posting's own words when you've used those words."""
    lines = []
    for skill in _by_weight(resume["skills"], asked):
        extra = [t for t in _claimable_terms(skill, asked, vocab) if t.lower() != skill.lower()]
        lines.append(f"{skill} ({', '.join(extra)})" if extra else skill)
    return lines + resume.get("other_tools", [])


def pick_projects(resume, asked, limit):
    scored = []
    for project in resume["projects"]:
        bullets = sorted(project["bullets"], key=lambda b: -bullet_score(b, asked))
        scored.append((sum(bullet_score(b, asked) for b in bullets), {**project, "bullets": bullets}))
    scored.sort(key=lambda pair: -pair[0])
    return [project for _, project in scored[:limit]]


def tailor_experience(resume, asked, limit):
    """Keep every job (full history), best-matching bullets first."""
    jobs = []
    for job in resume["experience"]:
        bullets = sorted(job["bullets"], key=lambda b: -bullet_score(b, asked))[:limit]
        jobs.append({**job, "bullets": bullets})
    return jobs


def top_suggestions(resume, asked, count=5):
    """The 3 to 5 bullets that best answer this posting, each with the posting line it answers."""
    ranked = sorted(_bullets(resume), key=lambda pair: -bullet_score(pair[1], asked))
    picks = []
    for source, bullet in ranked:
        if len(picks) == count or bullet_score(bullet, asked) == 0:
            break
        matched = _by_weight([t for t in bullet["tags"] if t in asked], asked)
        picks.append({"text": bullet["text"], "source": source,
                      "matches": matched, "quote": asked[matched[0]]["quote"]})
    return picks


def find_gaps(resume, asked, vocab):
    """Skill gaps: keywords you don't have. Word gaps: you have the skill, but not the posting's exact word."""
    skill_gaps = [{"keyword": n, "quote": d["quote"]} for n, d in asked.items() if n not in resume["skills"]]
    word_gaps = []
    for name, data in asked.items():
        if name in resume["skills"]:
            missing = [t for t in data["terms"] if not find_terms(vocab, [t])]
            if missing:
                word_gaps.append({"keyword": name, "terms": missing})
    return skill_gaps, word_gaps


def untailored(resume, layout):
    """The same resume with NO tailoring: original order, plain skill names, same page limits.
    This is the fair 'before' to compare the tailored version against."""
    vocab = resume_vocabulary(resume)
    return {
        "summary": build_summary(resume, {}, None, vocab),
        "skills": build_skills(resume, {}, vocab),
        "projects": pick_projects(resume, {}, layout.get("max_projects", 3)),
        "experience": tailor_experience(resume, {}, layout.get("max_bullets_per_job", 3)),
    }


def tailor(listing, resume, keywords, layout):
    asked = analyze_posting(f"{listing.title}. {listing.description}", keywords)
    vocab = resume_vocabulary(resume)
    skill_gaps, word_gaps = find_gaps(resume, asked, vocab)
    return {
        "listing": listing,
        "asked": asked,
        "summary": build_summary(resume, asked, listing.title, vocab),
        "skills": build_skills(resume, asked, vocab),
        "projects": pick_projects(resume, asked, layout.get("max_projects", 3)),
        "experience": tailor_experience(resume, asked, layout.get("max_bullets_per_job", 3)),
        "suggestions": top_suggestions(resume, asked),
        "skill_gaps": skill_gaps,
        "word_gaps": word_gaps,
    }
