"""Find out which company career boards (Greenhouse / Lever) currently work, and how many openings each has.

    cd backend && python scripts/check_company_boards.py

Boards marked verified=False in app/data/companies_catalog.py are best guesses. Working ones are used by the
Job Board automatically (jobs that apply directly on the company site); broken ones are skipped at sync time.
To add a company: open its careers page; if the URL looks like boards.greenhouse.io/<token> or jobs.lever.co/<token>,
add {"company": "...", "ats": "greenhouse"|"lever", "token": "<token>"} to COMPANY_BOARDS.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.data.companies_catalog import COMPANY_BOARDS  # noqa: E402
from app.services import job_providers  # noqa: E402


async def main():
    fetch = {"greenhouse": job_providers.fetch_greenhouse, "lever": job_providers.fetch_lever}
    results = await asyncio.gather(*[fetch[b["ats"]](b["token"], b["company"]) for b in COMPANY_BOARDS])
    for b, (jobs, err) in zip(COMPANY_BOARDS, results):
        status = f"{len(jobs):4d} openings" if not err else f"FAILED ({err})"
        print(f"{b['company']:14} {b['ats']:10} {b['token']:36} {status}")


if __name__ == "__main__":
    asyncio.run(main())
