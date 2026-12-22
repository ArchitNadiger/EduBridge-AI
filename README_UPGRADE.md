# EduBridge AI - Big Upgrade (cumulative patch)

This zip contains the Job Board module AND everything below. Copy the contents of the `edubridge-ai` folder
over your project (accept overwrites). Your `.env`, database and uploads are NOT in the zip, so they stay as they are.
New tables/columns are added automatically on first start; your students and data are kept.

## What changed
1. **Roles**: 67 career roles in 8 categories (software, AI & data, cybersecurity x16, cloud/DevOps, networking, QA, product, emerging). One searchable, grouped dropdown everywhere (register, onboarding, profile, roadmap). Each role carries skills, learning tracks, certifications, job-search term and typical companies; the roadmap page shows a "role hub" connecting all of it.
2. **Roadmap & layout**: each step is a large timeline card (subtopics, prerequisites, milestone, actions). Roomier cards across resources, companies, events and games.
3. **Learning Library**: ~300 resources: docs, video courses/channels, labs/CTFs, roadmaps and certifications; AI tools (Claude, Anthropic Academy, MCP, Google Antigravity, Cursor, Copilot...), full cybersecurity paths, C/C++/Java/Python, cloud, data, mobile, embedded. Filters: domain, format, cost, level, role, skill.
4. **Games**: wider cards plus 4 new games (Pattern Cracker, Big-O Duel, Output Oracle, Threat Hunter). 10 total.
5. **Resume & skill review fixes**: aliases ("ReactJS" = React), transparent ATS score breakdown, evidence check for skills, role-fit across ALL roles, next actions (learn/build/verify), no XP farming by re-uploading the same resume, re-processing keeps your confirm/reject choices, manual skills are normalised.
6. **Resume -> Jobs**: "Find recommended jobs" opens the Job Board pre-filtered by the resume's skills and best-fit roles.
7. **Companies**: Tier 1/2/3 company catalog (~75 companies) with logos, indicative CTC bands, roles, careers links. Jobs from company career boards (Greenhouse/Lever) apply directly on the company site; every job whose company is in the catalog also gets an official "careers" button.
8. **Projects**: 56 projects (44 new) across AI, cybersecurity, cloud, fintech, data, embedded; past / ongoing / future, tagged by company.
9. **Events**: real upcoming events (Dec 2026 - 2027) with venue, Google Maps link, directions from your current location, map preview, "events near me", add-to-calendar.

## Run locally (Windows PowerShell; no Docker needed)
    # Terminal 1 - backend
    cd edubridge-ai\backend
    .\.venv\Scripts\Activate.ps1          # or recreate: python -m venv .venv ; pip install -r requirements.txt
    # optional, in .env:  ADZUNA_APP_ID=...  ADZUNA_APP_KEY=...  (free: developer.adzuna.com)
    uvicorn app.main:app --reload --port 8000

    # Terminal 2 - frontend
    cd edubridge-ai\frontend
    npm install
    npm run dev                            # http://localhost:5173

Demo login: use the demo button, or archit@biet.edu / edubridge123.
Tests: `cd backend; python -m pytest -q`.

## Keep it honest / maintainable
- `python scripts/check_links.py` re-checks every resource, careers and event URL (sites move). Run it before demos.
- `python scripts/check_company_boards.py` shows which company career boards currently work.
- Company CTC bands are indicative campus ranges (from your placement notes), not offers.
- Project briefs are inspired by public company domains, not internal projects.
- Events: dates came from public listings in Dec 2026; each card says to confirm on the organiser's site.
- LinkedIn/Naukri/Indeed/Unstop have no free job feed and forbid scraping, so the app links out to them.
- Logos load at runtime from the company domain (Google/DuckDuckGo favicon services) and are trademarks of their owners.
