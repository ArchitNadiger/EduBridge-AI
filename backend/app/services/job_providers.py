"""Job provider adapters.

Each adapter calls an official/public job API and returns a list of *raw-normalised* dicts:

    external_id, title, company, company_logo_url, location, job_type, description (plain or HTML),
    apply_url, category, posted_at (aware datetime | None),
    salary_min, salary_max, salary_currency, salary_text, salary_is_predicted

Skill extraction, level detection, work-mode detection etc. happen later in job_service so every
provider is treated identically. Adapters never raise: they return (jobs, error_message).

Why APIs and not scraping: LinkedIn / Naukri / Indeed forbid scraping in their terms and block it,
so a scraper would break within days and could get your project blocked. Adzuna (aggregates
thousands of employer / board listings, supports India) and Remotive (remote jobs, no key) are
meant to be consumed this way.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import httpx

from ..config import settings

HTTP_TIMEOUT = 12.0
USER_AGENT = "EduBridgeAI/2.0 (student career platform; contact: project admin)"


def _parse_dt(value: Any) -> Optional[datetime]:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _to_float(value: Any) -> Optional[float]:
    try:
        return float(value) if value not in (None, "") else None
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------------------------
# Adzuna  (https://developer.adzuna.com/)  - needs ADZUNA_APP_ID / ADZUNA_APP_KEY
# ---------------------------------------------------------------------------------------------
ADZUNA_CURRENCY = {"in": "INR", "gb": "GBP", "us": "USD", "au": "AUD", "ca": "CAD", "sg": "SGD"}


def adzuna_enabled() -> bool:
    return bool(settings.ADZUNA_APP_ID and settings.ADZUNA_APP_KEY)


async def fetch_adzuna(
    what: str,
    where: str = "",
    page: int = 1,
    results_per_page: int = 30,
    client: Optional[httpx.AsyncClient] = None,
) -> Tuple[List[Dict[str, Any]], str]:
    if not adzuna_enabled():
        return [], "Adzuna keys not configured"
    country = settings.ADZUNA_COUNTRY.lower()
    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"
    params = {
        "app_id": settings.ADZUNA_APP_ID,
        "app_key": settings.ADZUNA_APP_KEY,
        "results_per_page": results_per_page,
        "what": what,
        "sort_by": "date",
        "content-type": "application/json",
    }
    if where:
        params["where"] = where

    owns_client = client is None
    client = client or httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers={"User-Agent": USER_AGENT})
    try:
        resp = await client.get(url, params=params)
        if resp.status_code in (401, 403):
            return [], "Adzuna rejected the API keys (401/403)"
        resp.raise_for_status()
        payload = resp.json()
    except Exception as exc:  # network, JSON, 5xx ...
        return [], f"Adzuna request failed: {type(exc).__name__}"
    finally:
        if owns_client:
            await client.aclose()

    currency = ADZUNA_CURRENCY.get(country, "")
    jobs: List[Dict[str, Any]] = []
    for r in payload.get("results", []):
        if not r.get("id") or not r.get("title"):
            continue
        contract = " ".join(filter(None, [r.get("contract_time", ""), r.get("contract_type", "")])).lower()
        jobs.append(
            {
                "external_id": str(r["id"]),
                "title": str(r["title"]).strip(),
                "company": ((r.get("company") or {}).get("display_name") or "").strip(),
                "company_logo_url": "",  # Adzuna does not supply logos
                "location": ((r.get("location") or {}).get("display_name") or "").strip(),
                "job_type": "Part-time" if "part" in contract else "Contract" if "contract" in contract else "Full-time",
                "description": r.get("description") or "",  # Adzuna returns a truncated snippet
                "apply_url": r.get("redirect_url") or "",
                "category": ((r.get("category") or {}).get("label") or "").strip(),
                "posted_at": _parse_dt(r.get("created")),
                "salary_min": _to_float(r.get("salary_min")),
                "salary_max": _to_float(r.get("salary_max")),
                "salary_currency": currency,
                "salary_text": "",
                "salary_is_predicted": str(r.get("salary_is_predicted", "0")) == "1",
            }
        )
    return jobs, ""


# ---------------------------------------------------------------------------------------------
# Remotive  (https://github.com/remotive-com/remote-jobs-api) - public, no key
# Their server-side filters are unreliable, so we always filter client-side.
# ---------------------------------------------------------------------------------------------
def _remote_region_ok(candidate_location: str) -> bool:
    loc = (candidate_location or "").lower().strip()
    if not loc:
        return True  # unspecified -> assume open
    return any(region in loc for region in settings.JOB_REMOTE_REGIONS)


async def fetch_remotive(
    categories: Tuple[str, ...] = ("software-dev", "data"),
    limit: int = 100,
    client: Optional[httpx.AsyncClient] = None,
) -> Tuple[List[Dict[str, Any]], str]:
    owns_client = client is None
    client = client or httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers={"User-Agent": USER_AGENT})
    jobs: Dict[str, Dict[str, Any]] = {}
    errors: List[str] = []
    try:
        for cat in categories:
            try:
                resp = await client.get("https://remotive.com/api/remote-jobs", params={"category": cat, "limit": limit})
                resp.raise_for_status()
                rows = resp.json().get("jobs", [])
            except Exception as exc:
                errors.append(f"Remotive[{cat}] failed: {type(exc).__name__}")
                continue
            for r in rows:
                if not r.get("id") or not r.get("title"):
                    continue
                if not _remote_region_ok(r.get("candidate_required_location", "")):
                    continue  # e.g. "USA only" - a student in India cannot take it
                jt = str(r.get("job_type") or "full_time").replace("_", "-").title()
                jobs[str(r["id"])] = {
                    "external_id": str(r["id"]),
                    "title": str(r["title"]).strip(),
                    "company": (r.get("company_name") or "").strip(),
                    "company_logo_url": r.get("company_logo") or "",
                    "location": f"Remote - {r.get('candidate_required_location') or 'Worldwide'}",
                    "job_type": jt,
                    "description": r.get("description") or "",  # HTML
                    "apply_url": r.get("url") or "",
                    "category": r.get("category") or "",
                    "posted_at": _parse_dt(r.get("publication_date")),
                    "salary_min": None,
                    "salary_max": None,
                    "salary_currency": "",
                    "salary_text": (r.get("salary") or "").strip(),
                    "salary_is_predicted": False,
                    "_tags": r.get("tags") or [],
                    "_force_remote": True,
                }
    finally:
        if owns_client:
            await client.aclose()
    return list(jobs.values()), "; ".join(errors)


# ---------------------------------------------------------------------------------------------
# Company career boards (Applicant Tracking Systems with public JSON feeds).
# These jobs apply DIRECTLY on the employer's own hiring page - no aggregator in between.
# ---------------------------------------------------------------------------------------------
def _ms_to_dt(value: Any) -> Optional[datetime]:
    try:
        return datetime.fromtimestamp(int(value) / 1000, tz=timezone.utc)
    except (TypeError, ValueError, OSError):
        return None


async def fetch_greenhouse(
    token: str, company: str, client: Optional[httpx.AsyncClient] = None
) -> Tuple[List[Dict[str, Any]], str]:
    """GET boards-api.greenhouse.io/v1/boards/<token>/jobs?content=true (public, no key)."""
    import html as _html

    owns = client is None
    client = client or httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers={"User-Agent": USER_AGENT})
    try:
        resp = await client.get(
            f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs",
            params={"content": "true", "pay_transparency": "true"},
        )
        if resp.status_code == 404:
            return [], f"Greenhouse board '{token}' not found"
        resp.raise_for_status()
        rows = resp.json().get("jobs", [])
    except Exception as exc:
        return [], f"Greenhouse[{token}] failed: {type(exc).__name__}"
    finally:
        if owns:
            await client.aclose()

    jobs: List[Dict[str, Any]] = []
    for r in rows:
        if not r.get("id") or not r.get("title"):
            continue
        sal_min = sal_max = None
        cur = ""
        ranges = r.get("pay_input_ranges") or []
        if ranges and isinstance(ranges[0], dict):
            try:
                sal_min = float(ranges[0].get("min_cents", 0)) / 100 or None
                sal_max = float(ranges[0].get("max_cents", 0)) / 100 or None
                cur = str(ranges[0].get("currency_type") or "")
            except (TypeError, ValueError):
                sal_min = sal_max = None
        depts = ", ".join(d.get("name", "") for d in (r.get("departments") or []) if isinstance(d, dict))
        jobs.append(
            {
                "external_id": f"{token}-{r['id']}",
                "title": str(r["title"]).strip(),
                "company": company,
                "company_logo_url": "",
                "location": ((r.get("location") or {}).get("name") or "").strip(),
                "job_type": "Full-time",
                "description": _html.unescape(r.get("content") or ""),  # Greenhouse HTML-escapes its content
                "apply_url": r.get("absolute_url") or "",
                "category": depts[:120],
                "posted_at": _parse_dt(r.get("updated_at") or r.get("first_published")),
                "salary_min": sal_min,
                "salary_max": sal_max,
                "salary_currency": cur,
                "salary_text": "",
                "salary_is_predicted": False,
                "_direct": True,
            }
        )
    return jobs, ""


async def fetch_lever(
    token: str, company: str, client: Optional[httpx.AsyncClient] = None
) -> Tuple[List[Dict[str, Any]], str]:
    """GET api.lever.co/v0/postings/<token>?mode=json (public, no key)."""
    owns = client is None
    client = client or httpx.AsyncClient(timeout=HTTP_TIMEOUT, headers={"User-Agent": USER_AGENT})
    try:
        resp = await client.get(f"https://api.lever.co/v0/postings/{token}", params={"mode": "json"})
        if resp.status_code == 404:
            return [], f"Lever site '{token}' not found"
        resp.raise_for_status()
        rows = resp.json()
    except Exception as exc:
        return [], f"Lever[{token}] failed: {type(exc).__name__}"
    finally:
        if owns:
            await client.aclose()

    jobs: List[Dict[str, Any]] = []
    for r in rows if isinstance(rows, list) else []:
        if not r.get("id") or not r.get("text"):
            continue
        cats = r.get("categories") or {}
        body = r.get("descriptionPlain") or ""
        for block in r.get("lists") or []:
            if isinstance(block, dict):
                body += f"\n\n{block.get('text', '')}\n" + (block.get("content") or "")
        sr = r.get("salaryRange") or {}
        jobs.append(
            {
                "external_id": f"{token}-{r['id']}",
                "title": str(r["text"]).strip(),
                "company": company,
                "company_logo_url": "",
                "location": (cats.get("location") or "").strip(),
                "job_type": "Part-time" if "part" in str(cats.get("commitment", "")).lower() else "Full-time",
                "description": body,
                "apply_url": r.get("applyUrl") or r.get("hostedUrl") or "",
                "category": (cats.get("team") or cats.get("department") or "")[:120],
                "posted_at": _ms_to_dt(r.get("createdAt")),
                "salary_min": _to_float(sr.get("min")),
                "salary_max": _to_float(sr.get("max")),
                "salary_currency": str(sr.get("currency") or ""),
                "salary_text": "",
                "salary_is_predicted": False,
                "_force_remote": str(r.get("workplaceType", "")).lower() == "remote",
                "_direct": True,
            }
        )
    return jobs, ""
