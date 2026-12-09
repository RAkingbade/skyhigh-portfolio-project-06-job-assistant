# Job Search Assistant

A local-first tool that **finds** entry-level cloud job listings from public APIs, **tailors** your resume to one listing, **tracks** your pipeline, and **prepares a DRAFT review packet**. Then it stops. A human reviews the packet and applies on the company's own site.

Built as the SkyHigh Academy capstone (Portfolio Project 6), shipped ticket by ticket with one self-reviewed pull request per ticket.

---

## Where automation stops, and why

This tool deliberately ends at **"here's your packet, go send it yourself."** It never submits applications, fills out forms, or emails anyone. Auto-applying is banned by the terms of service of LinkedIn, Indeed, and the major applicant tracking systems, and it sends obviously robotic applications under a real person's name. Beyond the rules, a resume is a set of claims you'll be asked to defend in an interview, so a human has to read every line and own it. The tool does the tedious, error-prone work (searching thousands of listings, matching keywords, tracking status) and leaves the judgment to the person: which jobs are a real fit, which claims are true, and when to click submit. That line is enforced in the code, not just promised: everything is labeled DRAFT, the resume file is named `DRAFT-...docx` so sending it requires a deliberate rename, the "Mark as Applied" button stays locked until the human confirms they applied themselves, and the review path contains no network or email code at all.

---

## What it does

| Step | Command / place | What happens |
|---|---|---|
| 1. Find | `python -m app.aggregate` | Pulls listings from Greenhouse, Lever, and Ashby public APIs plus an RSS feed, normalizes them into one schema, removes duplicates, filters by your role profile, saves `data/listings.json` |
| 2. Tailor | `python -m app.tailor 3` | Builds a tailored resume for listing #3, a match score, 3 to 5 bullet suggestions (each quoting the posting line it answers), and a keyword gap report |
| 3. Track | `python -m streamlit run app/view.py` | A pipeline view on `localhost:8501` with filter, sort, and status updates, stored in a local SQLite file |
| 4. Review | Review packet section of the view | Generates a DRAFT packet (Markdown + Word resume) in `output/packets/`, then waits for your decision: Reviewed, Applied (you sent it yourself), or Skipped |

---

## Quick start

**Requirements:** Python 3.11 or newer (developed and tested on Python 3.14, Ubuntu), Git.

```bash
# 1. Clone
git clone https://github.com/RAkingbade/skyhigh-portfolio-project-06-job-assistant.git
cd skyhigh-portfolio-project-06-job-assistant

# 2. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # run this again in every new terminal

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your private files from the examples (both are git-ignored)
cp .env.example .env
cp profile/contact.example.yaml profile/contact.yaml
#    then edit profile/contact.yaml with your real contact info

# 5. Find jobs
python -m app.aggregate

# 6. Tailor your resume to one listing
python -m app.tailor --list      # numbered list with match scores
python -m app.tailor 1           # writes output/01-<company>-<title>/

# 7. Open your pipeline
python -m streamlit run app/view.py
#    then open http://localhost:8501 and click "Import latest aggregator results"
```

**Expected first run:** each source prints a listing count, a deliberately dead source (`greenhouse:nava`) prints `SKIPPED (404 ...)` without stopping the run, and the summary shows Pulled > After dedupe > Kept.

**Troubleshooting**
- `ModuleNotFoundError`: the virtual environment isn't active. Run `source .venv/bin/activate`.
- `No listings saved yet`: run `python -m app.aggregate` first.
- The view can't find the `app` package: start it with `python -m streamlit run app/view.py` from the project root, not plain `streamlit run`.

---

## Architecture

```mermaid
flowchart LR
    subgraph ROLE["Role-specific (config/, profile/, research/)"]
        SRC["sources.yaml"]
        PROF["role_profile.yaml"]
        KW["keywords.yaml"]
        RES["base_resume.yaml + contact.yaml"]
    end

    GH["Greenhouse API"] --> AGG
    LV["Lever API"] --> AGG
    AS["Ashby API"] --> AGG
    RSS["RSS feed"] --> AGG

    SRC --> AGG["aggregate.py: normalize, dedupe, filter"]
    PROF --> AGG
    AGG --> JSON[("data/listings.json")]
    JSON --> DB[("SQLite tracker: data/tracker.db")]
    DB <--> VIEW["Streamlit view: localhost:8501"]

    KW --> ENG["Tailoring engine"]
    RES --> ENG
    VIEW --> ENG
    ENG --> PKT["DRAFT review packet: output/packets/"]
    PKT --> HUMAN{{"HUMAN reviews and applies on the company's site"}}
    HUMAN -->|records decision| VIEW

    style HUMAN fill:#fde68a,stroke:#b45309,color:#000
```

**Data flow in one sentence:** public APIs → one common `Listing` shape → filtered JSON → SQLite tracker → tailored DRAFT packet → a human decides.

| Path | Role |
|---|---|
| `app/models.py` | The common `Listing` schema every source is converted into |
| `app/sources/` | One reader per source type (`greenhouse.py`, `lever.py`, `ashby.py`, `rss.py`) plus shared HTTP/date helpers in `common.py` |
| `app/aggregate.py` | Runs every configured source, skips dead ones, then dedupes and filters |
| `app/dedupe.py`, `app/filters.py` | Duplicate removal; role, seniority, location, clearance, and experience checks |
| `app/tailoring/` | `engine.py` (scoring, tailoring, gaps) and `render.py` (Markdown output) |
| `app/tailor.py` | CLI for tailoring one listing |
| `app/tracker/db.py` | SQLite storage, statuses, safe schema migration, decision recording |
| `app/review/` | DRAFT packet builder and ATS-friendly Word resume writer |
| `app/view.py` | Streamlit pipeline view and review step |
| `.streamlit/config.toml` | Binds the view to localhost only, disables usage stats, hides the Deploy button |

---

## Generic plumbing vs. role-specific logic

The code in `app/` knows **how** to do things. The files in `config/`, `profile/`, and `research/` decide **what** to do. To retarget the tool, you edit the second column and never touch the first.

| Generic plumbing (`app/`, don't need to change) | Role-specific logic (edit these) |
|---|---|
| Calling Greenhouse, Lever, Ashby, and RSS | **Which** companies and feeds: `config/sources.yaml` |
| Normalizing into one schema, deduping | n/a |
| The filter methods (whole-word matching, location tagging, clearance detection, years parsing) | **What** to keep: role words, exclude words, max years, locations, accepted clearance levels in `config/role_profile.yaml` |
| Keyword matching, scoring, gap detection, tailoring | **Which** keywords matter and their synonyms: `config/keywords.yaml` (built from `research/ROLE-RESEARCH.md`) |
| Rendering the resume, Markdown, and Word files | **Your** skills, projects, jobs, and bullets: `profile/base_resume.yaml`; contact info: `profile/contact.yaml` |
| SQLite tracker, statuses, Streamlit view, review packet | n/a |

---

## How to adapt this for a different role

Example: switching from Junior Cloud Engineer to **Junior Data Analyst**.

1. **Research the role.** Copy the structure of `research/ROLE-RESEARCH.md`: pick 3 real postings, list 8 to 12 keywords with how often they appear, and write a one-paragraph target profile.

2. **Pick sources** in `config/sources.yaml`. Find a company's board name from its careers URL:
   - `boards.greenhouse.io/<name>` or `job-boards.greenhouse.io/<name>` → `greenhouse: [<name>]`
   - `jobs.lever.co/<name>` → `lever: [<name>]`
   - `jobs.ashbyhq.com/<name>` → `ashby: [<name>]`

   A wrong name is fine: it shows up as `SKIPPED (404)` and the run continues.

3. **Set your filters** in `config/role_profile.yaml`:
   ```yaml
   role_words: [data analyst, analytics, business intelligence, bi analyst]
   exclude_words: [senior, sr, staff, principal, lead, manager, director]
   max_years: 2
   ```
   Change `location.local_places` to your metro area. If you hold a clearance, add `active_required` to `clearance.accept`.

4. **Replace the keywords** in `config/keywords.yaml` with your research. Each keyword lists the ways a posting might say it:
   ```yaml
   keywords:
     SQL: [sql, postgresql, mysql, queries]
     Dashboards: [tableau, power bi, looker, dashboard, dashboards]
   ```

5. **Write your resume as data** in `profile/base_resume.yaml`. Every bullet gets `tags` (the keyword names it proves). List only skills you can honestly claim under `skills`. Then check for typos:
   ```bash
   python - << 'PY'
   import yaml
   kw = set(yaml.safe_load(open("config/keywords.yaml"))["keywords"])
   r = yaml.safe_load(open("profile/base_resume.yaml"))
   tags = {t for s in r["projects"] + r["experience"] for b in s["bullets"] for t in b["tags"]}
   print("unknown skills:", [s for s in r["skills"] if s not in kw] or "none")
   print("unknown tags:", sorted(tags - kw) or "none")
   PY
   ```

6. **Run it:** `python -m app.aggregate`, then `python -m app.tailor --list`, then open the view.

---

## Guardrails

- **No auto-submission.** The tool prepares; a human reviews and applies. See "Where automation stops" above.
- **No scraping.** Only official public APIs (Greenhouse, Lever, Ashby) and an RSS feed. Not used: LinkedIn, Indeed, Built In, Wellfound (no public API, so it would require scraping).
- **$0, local-first.** Everything runs on your computer. No deployment, no hosted database, no always-on compute. The view is bound to `localhost`.
- **No secrets or personal info in the repo.** `.env`, `profile/contact.yaml`, `data/`, and `output/` are git-ignored; `.env.example` and `contact.example.yaml` show the shape.
- **The tailoring engine never invents experience.** It only reuses words that already appear in your own resume, and reports everything else as a gap.

---

## Known limitations

- **The match score is an estimate**, not a real company ATS score. It only knows the keywords in `config/keywords.yaml`, so a posting that asks for unlisted skills can still score high.
- **Filters are keyword rules**, so some wrong jobs slip through and some right ones get hidden. Every listing still needs a human read.
- **Clearance detection** can miss unusual wording (some postings near Fort Meade show "none" but likely require a clearance).
- **Dedupe** misses duplicates when two sources name the same company differently.
- **Listing numbers** in `python -m app.tailor --list` change when you re-run the aggregator.

## Ideas for v2

- Auto-mark tracked listings as **Closed** when they disappear from the API (`last_seen` is already recorded)
- An optional LLM rewrite mode (key in `.env`, prompt in an editable file) that still passes through the honesty guard
- A `python -m app.validate` command for config files
- Per-source display names so dedupe catches cross-source duplicates

---

## How this was built

One ticket, one branch, one self-reviewed pull request at a time:

| Ticket | Pull request |
|---|---|
| 0. Role Research | [#7](https://github.com/RAkingbade/skyhigh-portfolio-project-06-job-assistant/pull/7) |
| 1. Listing Aggregation | [#8](https://github.com/RAkingbade/skyhigh-portfolio-project-06-job-assistant/pull/8) |
| 2. Tailoring Engine | [#9](https://github.com/RAkingbade/skyhigh-portfolio-project-06-job-assistant/pull/9) |
| 3. Tracker + Local View | [#10](https://github.com/RAkingbade/skyhigh-portfolio-project-06-job-assistant/pull/10) |
| 4. Review & Output Step | [#11](https://github.com/RAkingbade/skyhigh-portfolio-project-06-job-assistant/pull/11) |
| 5. Documentation for Reuse | this PR |
