"""Check that every learning-resource, company-careers and event URL still works.

    cd backend && python scripts/check_links.py            # everything
    python scripts/check_links.py --only resources         # resources | companies | events
    python scripts/check_links.py --fail-only               # print only broken links

Sites move and block bots, so treat results as a to-do list, not gospel:
  OK        2xx/3xx
  BLOCKED   401/403/429 - usually a bot wall, the page is probably fine in a browser
  BROKEN    404/410/DNS/timeout - fix or replace the URL in app/data/*.py
"""
import argparse
import asyncio
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.data.catalog import LEARNING_RESOURCES, TECH_EVENTS  # noqa: E402
from app.data.companies_catalog import COMPANIES  # noqa: E402

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; EduBridgeLinkCheck/1.0)"}


async def check(client, sem, label, url):
    async with sem:
        try:
            r = await client.head(url, follow_redirects=True)
            if r.status_code in (403, 405, 501):  # many sites reject HEAD
                r = await client.get(url, follow_redirects=True)
            code = r.status_code
        except Exception as exc:
            return label, url, "BROKEN", type(exc).__name__
        if code < 400:
            return label, url, "OK", str(code)
        if code in (401, 403, 429):
            return label, url, "BLOCKED", str(code)
        return label, url, "BROKEN", str(code)


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["resources", "companies", "events"])
    ap.add_argument("--fail-only", action="store_true")
    args = ap.parse_args()

    items = []
    if args.only in (None, "resources"):
        items += [(f"resource: {r['title']}", r["url"]) for r in LEARNING_RESOURCES]
    if args.only in (None, "companies"):
        items += [(f"company: {c['name']}", c["careers_url"]) for c in COMPANIES]
    if args.only in (None, "events"):
        items += [(f"event: {e['title']}", e["registration_url"]) for e in TECH_EVENTS if e.get("registration_url")]

    sem = asyncio.Semaphore(12)
    async with httpx.AsyncClient(timeout=15, headers=HEADERS) as client:
        results = await asyncio.gather(*[check(client, sem, label, url) for label, url in items])
    counts = {"OK": 0, "BLOCKED": 0, "BROKEN": 0}
    for label, url, status, detail in sorted(results, key=lambda x: x[2]):
        counts[status] += 1
        if status != "OK" or not args.fail_only:
            print(f"{status:8} {detail:>16}  {label}  ->  {url}")
    print("\nSummary:", counts, f"of {len(results)} links")
    sys.exit(1 if counts["BROKEN"] else 0)


if __name__ == "__main__":
    asyncio.run(main())
