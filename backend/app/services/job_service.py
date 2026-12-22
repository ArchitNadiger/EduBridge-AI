"""Jobs module core: normalise provider data, extract skills, rank against the student's skill profile."""
from __future__ import annotations

import hashlib
import html
import json
import re
import statistics
from collections import Counter
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple

import httpx
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from ..config import settings
from ..data.catalog import ROLE_CATALOG
from ..data.companies_catalog import COMPANIES, COMPANY_BOARDS, TIER_INFO
from ..models import JobListing, JobSyncLog, Student, StudentSkill
from ..routers.helpers import loads_list
from . import job_providers
from .skill_normalizer import find_skills

# ---------------------------------------------------------------------------------------------
# Skill extraction (taxonomy + aliases + a few extra industry terms)
# ---------------------------------------------------------------------------------------------
def extract_tech_skills(text: str, extra_tags: Sequence[str] = ()) -> List[str]:
    return find_skills(text, extra_tags, limit=14)


# ---------------------------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------------------------
def strip_html(raw: str) -> str:
    if not raw:
        return ""
    text = re.sub(r"(?i)<\s*(br|/p|/div|/h\d|/ul|/ol)\s*/?>", "\n", raw)
    text = re.sub(r"(?i)<\s*li[^>]*>", "\n- ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


_REQ_HEADING = re.compile(
    r"(?im)^\W*(requirements?|qualifications?|what you(?:'|’)?ll need|what we(?:'|’)?re looking for|who you are|"
    r"skills?(?: required)?|eligibility|must[- ]have)\W*$"
)
_REQ_HINT = re.compile(r"(?i)\b(experience|degree|b\.?e\.?|b\.?tech|knowledge|proficien|familiar|must|should|required|ability|understanding)\b")


def extract_requirements(text: str, limit: int = 7) -> List[str]:
    lines = [ln.strip(" \t-•*·") for ln in text.splitlines()]
    out: List[str] = []
    lines_iter = iter(enumerate(lines))
    for i, ln in lines_iter:
        if _REQ_HEADING.match(ln or ""):
            for nxt in lines[i + 1 : i + 14]:
                if not nxt:
                    if out:
                        break
                    continue
                if len(nxt) > 4 and not _REQ_HEADING.match(nxt) and len(nxt) < 260:
                    out.append(nxt)
                if len(out) >= limit:
                    return out
            if out:
                return out
    # fallback: requirement-like sentences
    for sent in re.split(r"(?<=[.!?])\s+|\n", text):
        s = sent.strip(" \t-•*·")
        if 15 < len(s) < 220 and _REQ_HINT.search(s):
            out.append(s)
        if len(out) >= limit:
            break
    return out


def detect_experience_level(title: str, description: str) -> str:
    t = title.lower()
    d = description.lower()
    if re.search(r"\b(intern|internship|trainee)\b", t):
        return "Internship"
    if re.search(r"\b(senior|sr\.?|lead|principal|staff|architect|head of|director|manager)\b", t):
        return "Senior"
    if re.search(r"\b(fresher|freshers|graduate|entry[- ]level|junior|jr\.?|associate)\b", t) or re.search(
        r"\b(freshers?|entry[- ]level|0\s*-\s*[12]\s*years?|recent graduates?|batch of 20\d\d)\b", d
    ):
        return "Fresher"
    m = re.search(r"(\d{1,2})\s*\+?\s*(?:-\s*\d{1,2}\s*)?years?", d)
    if m:
        yrs = int(m.group(1))
        return "Senior" if yrs >= 6 else "Mid" if yrs >= 3 else "Entry"
    return "Not specified"


def detect_work_mode(title: str, location: str, description: str, force_remote: bool = False) -> str:
    blob = f"{title} {location}".lower()
    if force_remote or re.search(r"\b(remote|work from home|wfh)\b", blob):
        return "Remote"
    if re.search(r"\bhybrid\b", blob) or re.search(r"\bhybrid\b", description.lower()):
        return "Hybrid"
    if re.search(r"\b(remote|work from home|wfh)\b", description[:600].lower()):
        return "Remote"
    return "On-site"


ROLE_FAMILIES = [
    ("ml_ai", r"machine learning|ml engineer|\bai\b|data scien|nlp|deep learning|llm"),
    ("data", r"data analy|data engineer|business intelligence|\bbi\b|analytics"),
    ("full_stack", r"full[- ]?stack"),
    ("frontend", r"front[- ]?end|react|angular|vue|ui developer"),
    ("backend", r"back[- ]?end|python|java\b|node|django|fastapi|api developer"),
    ("devops", r"devops|cloud|sre|site reliability|infrastructure"),
    ("qa", r"\bqa\b|test|quality assurance|sdet"),
    ("mobile", r"android|ios|flutter|mobile|react native"),
]


def role_family(title: str) -> str:
    t = title.lower()
    for name, pat in ROLE_FAMILIES:
        if re.search(pat, t):
            return name
    return "software"


def _slug_for(source: str, external_id: str) -> str:
    digest = hashlib.sha1(f"{source}:{external_id}".encode()).hexdigest()[:20]
    return f"{source}-{digest}"


# ---------------------------------------------------------------------------------------------
# Company matching: link any job to the tiered company catalog (logo domain, tier, official careers page)
# ---------------------------------------------------------------------------------------------
_SUFFIX = re.compile(r"\b(pvt|private|ltd|limited|inc|llc|llp|corp|corporation|plc|gmbh|india|software|solutions)\b\.?", re.I)


def normalize_company(name: str) -> str:
    n = re.sub(r"[^a-z0-9& ]+", " ", (name or "").lower())
    n = _SUFFIX.sub(" ", n)
    return re.sub(r"\s+", " ", n).strip()


def _build_company_index() -> Dict[str, Dict[str, Any]]:
    idx: Dict[str, Dict[str, Any]] = {}
    for c in COMPANIES:
        keys = {normalize_company(c["name"])} | {normalize_company(a) for a in c["aliases"]}
        for k in keys:
            if k:
                idx.setdefault(k, c)
    return idx


_COMPANY_INDEX = _build_company_index()


def match_company(name: str) -> Optional[Dict[str, Any]]:
    """Exact normalised match, or 'alias + extra words' (e.g. 'Amazon Development Centre India') for names >= 5 chars."""
    n = normalize_company(name)
    if not n:
        return None
    if n in _COMPANY_INDEX:
        return _COMPANY_INDEX[n]
    for key, comp in _COMPANY_INDEX.items():
        if len(key) >= 5 and n.startswith(key + " "):
            return comp
    return None


def public_company(c: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not c:
        return None
    return {k: c[k] for k in ("slug", "name", "domain", "tiers", "sector", "careers_url")}


# ---------------------------------------------------------------------------------------------
# Salary
# ---------------------------------------------------------------------------------------------
def _fmt_amount(value: float, currency: str) -> str:
    if currency == "INR":
        return f"{value / 100000:.1f}".rstrip("0").rstrip(".") + "L"
    if value >= 1000:
        return f"{value / 1000:.0f}k"
    return f"{value:.0f}"


def _fmt_range(lo: Optional[float], hi: Optional[float], currency: str) -> str:
    lo = lo or hi
    hi = hi or lo
    if not lo:
        return ""
    sym = {"INR": "₹", "USD": "$", "GBP": "£", "EUR": "€"}.get(currency, f"{currency} ")
    a, b = _fmt_amount(lo, currency), _fmt_amount(hi, currency)
    span = a if a == b else f"{a} – {b}"
    suffix = " per year (LPA)" if currency == "INR" else " / year"
    return f"{sym}{span}{suffix}"


def salary_benchmarks(db: Session) -> Dict[str, Dict[str, float]]:
    """Median listed salary per role family (INR only, real - not predicted - values, >=3 samples)."""
    rows = (
        db.query(JobListing)
        .filter(
            JobListing.is_active.is_(True),
            JobListing.salary_currency == "INR",
            JobListing.salary_is_predicted.is_(False),
            JobListing.salary_min.isnot(None),
        )
        .all()
    )
    buckets: Dict[str, List[Tuple[float, float]]] = {}
    for r in rows:
        buckets.setdefault(role_family(r.title), []).append((r.salary_min, r.salary_max or r.salary_min))
    return {
        fam: {"min": statistics.median(x[0] for x in vals), "max": statistics.median(x[1] for x in vals), "n": len(vals)}
        for fam, vals in buckets.items()
        if len(vals) >= 3
    }


def salary_info(job: JobListing, benchmarks: Dict[str, Dict[str, float]]) -> Dict[str, Any]:
    """Return {text, kind}: kind is listed | predicted | estimated | undisclosed - never invented silently."""
    if job.salary_min or job.salary_max:
        text = _fmt_range(job.salary_min, job.salary_max, job.salary_currency or "INR")
        if job.salary_is_predicted:
            return {"text": text, "kind": "predicted", "note": "Estimated by the job source, not stated by the employer"}
        return {"text": text, "kind": "listed", "note": "Listed by the employer"}
    if job.salary_text:
        return {"text": job.salary_text, "kind": "listed", "note": "Listed by the employer"}
    bench = benchmarks.get(role_family(job.title))
    if bench:
        text = _fmt_range(bench["min"], bench["max"], "INR")
        return {
            "text": text,
            "kind": "estimated",
            "note": f"Typical for similar roles (median of {int(bench['n'])} listings with disclosed pay) - not this employer's offer",
        }
    return {"text": "Not disclosed", "kind": "undisclosed", "note": ""}


# ---------------------------------------------------------------------------------------------
# Normalise + upsert
# ---------------------------------------------------------------------------------------------
def enrich(source: str, raw: Dict[str, Any]) -> Dict[str, Any]:
    description = strip_html(raw.get("description", ""))
    title = raw["title"]
    skills = extract_tech_skills(f"{title}\n{description}", raw.get("_tags", []))
    return {
        "source": source,
        "external_id": raw["external_id"],
        "slug": _slug_for(source, raw["external_id"]),
        "title": title[:220],
        "company": (raw.get("company") or "Company not disclosed")[:180],
        "company_logo_url": (raw.get("company_logo_url") or "")[:500],
        "location": (raw.get("location") or "")[:180],
        "work_mode": detect_work_mode(title, raw.get("location", ""), description, raw.get("_force_remote", False)),
        "job_type": raw.get("job_type", "Full-time"),
        "experience_level": detect_experience_level(title, description),
        "description": description[:6000],
        "requirements_json": json.dumps(extract_requirements(description)),
        "tech_skills_json": json.dumps(skills),
        "salary_min": raw.get("salary_min"),
        "salary_max": raw.get("salary_max"),
        "salary_currency": raw.get("salary_currency") or "INR",
        "salary_text": (raw.get("salary_text") or "")[:160],
        "salary_is_predicted": bool(raw.get("salary_is_predicted")),
        "apply_url": (raw.get("apply_url") or "")[:800],
        "category": (raw.get("category") or "")[:120],
        "posted_at": raw.get("posted_at"),
        "is_direct": bool(raw.get("_direct")),
    }


def upsert_jobs(db: Session, source: str, raw_jobs: List[Dict[str, Any]]) -> int:
    now = datetime.now(timezone.utc)
    count = 0
    for raw in raw_jobs:
        data = enrich(source, raw)
        if not data["apply_url"]:
            continue  # a job nobody can apply to is useless
        row = db.query(JobListing).filter_by(source=source, external_id=data["external_id"]).first()
        if row is None:
            row = JobListing(**data)
            db.add(row)
        else:
            for k, v in data.items():
                if k not in ("slug", "source", "external_id"):
                    setattr(row, k, v)
        row.fetched_at = now
        row.is_active = True
        count += 1
    db.commit()
    return count


def expire_old_jobs(db: Session) -> int:
    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.JOB_MAX_AGE_DAYS)
    rows = db.query(JobListing).filter(JobListing.is_active.is_(True)).all()
    n = 0
    for r in rows:
        ref = r.posted_at or r.fetched_at
        if ref is not None and ref.tzinfo is None:
            ref = ref.replace(tzinfo=timezone.utc)
        if ref and ref < cutoff:
            r.is_active = False
            n += 1
    db.commit()
    return n


# ---------------------------------------------------------------------------------------------
# Sync with cache (TTL per query key, shared across students so API quota is not burnt per user)
# ---------------------------------------------------------------------------------------------
def _recent_log(db: Session, query_key: str, minutes: float) -> Optional[JobSyncLog]:
    cutoff = datetime.now(timezone.utc) - timedelta(minutes=minutes)
    row = (
        db.query(JobSyncLog)
        .filter(JobSyncLog.query_key == query_key, JobSyncLog.status.in_(["ok", "error"]))
        .order_by(JobSyncLog.fetched_at.desc())
        .first()
    )
    if row is None:
        return None
    ts = row.fetched_at if row.fetched_at.tzinfo else row.fetched_at.replace(tzinfo=timezone.utc)
    return row if ts >= cutoff else None


def build_queries(student: Student, skill_rows: Sequence[StudentSkill], extra_roles: Sequence[str] = (), extra_skills: Sequence[str] = ()) -> List[str]:
    queries: List[str] = []
    for role in extra_roles[:2]:  # roles the resume already fits come first
        term = (ROLE_CATALOG.get(role) or {}).get("search_term") or role
        if term.lower() not in [q.lower() for q in queries]:
            queries.append(term)
    goal = (student.career_goal or "").strip()
    if goal:
        term = (ROLE_CATALOG.get(goal) or {}).get("search_term") or goal
        if term.lower() not in [q.lower() for q in queries]:
            queries.append(term)
    for role in loads_list(student.target_roles_json)[:2]:
        if role and role.lower() not in [q.lower() for q in queries]:
            queries.append(role)
    ranked = sorted(skill_rows, key=lambda s: (not s.is_verified, -(s.confidence_score or 0)))
    top = list(extra_skills[:2]) or [s.skill_name for s in ranked if s.skill_name][:2] or loads_list(student.skills_json)[:2]
    if top:
        queries.append(" ".join(top) + " developer")
    return queries[:3]


def sync_status(db: Session, queries: Sequence[str]) -> Dict[str, Any]:
    ttl_min = settings.JOB_SYNC_TTL_HOURS * 60
    stale = []
    if job_providers.adzuna_enabled():
        stale += [q for q in queries if _recent_log(db, f"adzuna:{settings.ADZUNA_COUNTRY}:{q.lower()}", ttl_min) is None]
    if _recent_log(db, "remotive:all", ttl_min) is None:
        stale.append("remotive")
    stale += [f"{b['ats']}:{b['token']}" for b in COMPANY_BOARDS if _recent_log(db, f"{b['ats']}:{b['token']}", ttl_min) is None]
    last = db.query(JobSyncLog).order_by(JobSyncLog.fetched_at.desc()).first()
    return {
        "needs_refresh": bool(stale),
        "adzuna_configured": job_providers.adzuna_enabled(),
        "last_synced_at": last.fetched_at.isoformat() if last and last.fetched_at else None,
    }


async def refresh_jobs(db: Session, queries: Sequence[str], force: bool = False) -> Dict[str, Any]:
    ttl_min = 10 if force else settings.JOB_SYNC_TTL_HOURS * 60  # even "force" is rate-limited to 10 min
    report: List[Dict[str, Any]] = []
    async with httpx.AsyncClient(timeout=job_providers.HTTP_TIMEOUT, headers={"User-Agent": job_providers.USER_AGENT}) as client:
        if job_providers.adzuna_enabled():
            for q in queries:
                key = f"adzuna:{settings.ADZUNA_COUNTRY}:{q.lower()}"
                if _recent_log(db, key, ttl_min):
                    report.append({"source": "adzuna", "query": q, "status": "cached"})
                    continue
                jobs, err = await job_providers.fetch_adzuna(q, client=client)
                n = upsert_jobs(db, "adzuna", jobs) if jobs else 0
                db.add(JobSyncLog(query_key=key, source="adzuna", result_count=n, status="error" if err else "ok", error=err))
                db.commit()
                report.append({"source": "adzuna", "query": q, "status": "error" if err else "ok", "count": n, "error": err})
        if _recent_log(db, "remotive:all", ttl_min):
            report.append({"source": "remotive", "status": "cached"})
        else:
            jobs, err = await job_providers.fetch_remotive(client=client)
            n = upsert_jobs(db, "remotive", jobs) if jobs else 0
            failed = bool(err) and not jobs
            db.add(JobSyncLog(query_key="remotive:all", source="remotive", result_count=n, status="error" if failed else "ok", error=err))
            db.commit()
            report.append({"source": "remotive", "status": "error" if failed else "ok", "count": n, "error": err})
    report += await _refresh_company_boards(db, ttl_min)
    expired = expire_old_jobs(db)
    return {"report": report, "expired": expired}


async def _refresh_company_boards(db: Session, ttl_min: float, only: Optional[str] = None) -> List[Dict[str, Any]]:
    """Pull openings straight from company career boards (Greenhouse / Lever). Broken tokens are logged and skipped."""
    import asyncio

    todo = [b for b in COMPANY_BOARDS if (only is None or normalize_company(b["company"]) == normalize_company(only))]
    todo = [b for b in todo if _recent_log(db, f"{b['ats']}:{b['token']}", ttl_min) is None]
    if not todo:
        return []
    async with httpx.AsyncClient(timeout=job_providers.HTTP_TIMEOUT, headers={"User-Agent": job_providers.USER_AGENT}) as client:
        fetchers = {"greenhouse": job_providers.fetch_greenhouse, "lever": job_providers.fetch_lever}
        results = await asyncio.gather(*[fetchers[b["ats"]](b["token"], b["company"], client=client) for b in todo])
    out = []
    for b, (jobs, err) in zip(todo, results):
        n = upsert_jobs(db, b["ats"], jobs) if jobs else 0
        status = "error" if err and not jobs else "ok"
        db.add(JobSyncLog(query_key=f"{b['ats']}:{b['token']}", source=b["ats"], result_count=n, status=status, error=err))
        db.commit()
        out.append({"source": b["ats"], "company": b["company"], "status": status, "count": n, "error": err})
    return out


async def refresh_company(db: Session, company: Dict[str, Any], force: bool = False) -> Dict[str, Any]:
    """On-demand: fetch openings for ONE company (its own board if we have one, plus an Adzuna search by name)."""
    ttl_min = 10 if force else settings.JOB_SYNC_TTL_HOURS * 60
    report = await _refresh_company_boards(db, ttl_min, only=company["name"])
    if job_providers.adzuna_enabled():
        key = f"adzuna:{settings.ADZUNA_COUNTRY}:co:{company['slug']}"
        if _recent_log(db, key, ttl_min):
            report.append({"source": "adzuna", "status": "cached"})
        else:
            jobs, err = await job_providers.fetch_adzuna(f"{company['name']}")
            mine = [j for j in jobs if match_company(j.get("company", "")) and match_company(j["company"])["slug"] == company["slug"]]
            n = upsert_jobs(db, "adzuna", mine) if mine else 0
            db.add(JobSyncLog(query_key=key, source="adzuna", result_count=n, status="error" if err else "ok", error=err))
            db.commit()
            report.append({"source": "adzuna", "status": "error" if err else "ok", "count": n, "error": err})
    return {"report": report}


# ---------------------------------------------------------------------------------------------
# Ranking against the Central Student Skill Profile
# ---------------------------------------------------------------------------------------------
STUDENT_LEVELS = {"Internship", "Fresher", "Entry", "Not specified"}


def rank_jobs(
    jobs: Sequence[JobListing],
    student: Student,
    skill_rows: Sequence[StudentSkill],
    benchmarks: Dict[str, Dict[str, float]],
    extra_skills: Sequence[str] = (),
    extra_roles: Sequence[str] = (),
) -> List[Dict[str, Any]]:
    if not jobs:
        return []
    prof = {r.skill_name.lower(): r for r in skill_rows}
    student_skills = {s.lower() for s in loads_list(student.skills_json)} | set(prof.keys()) | {s.lower() for s in extra_skills}
    interests = loads_list(student.interests_json)
    roles = [student.career_goal or ""] + loads_list(student.target_roles_json) + list(extra_roles)
    corpus = " ".join([*student_skills, *interests, *roles]).strip() or "software engineer"

    texts = [f"{j.title} {j.title} {j.category} {' '.join(loads_list(j.tech_skills_json))} {j.description[:800]}" for j in jobs]
    matrix = TfidfVectorizer(stop_words="english").fit_transform([corpus] + texts)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).flatten()
    role_tokens = {t for r in roles for t in re.findall(r"[a-z]{3,}", r.lower())} - {"engineer", "developer", "the", "and"}

    out: List[Dict[str, Any]] = []
    now = datetime.now(timezone.utc)
    for idx, j in enumerate(jobs):
        req = loads_list(j.tech_skills_json)
        matched, unverified, missing = [], [], []
        weighted = 0.0
        for s in req:
            row = prof.get(s.lower())
            if s.lower() in student_skills:
                matched.append(s)
                if row is not None and row.is_verified:
                    weighted += 1.0
                else:
                    weighted += 0.65
                    unverified.append(s)
            else:
                missing.append(s)
        denom = max(min(len(req), 8), 1)
        overlap = min(weighted / denom, 1.0) if req else 0.0
        title_tokens = set(re.findall(r"[a-z]{3,}", j.title.lower()))
        title_fit = 1.0 if role_tokens & title_tokens else 0.0
        level = j.experience_level or "Not specified"
        level_factor = 1.0 if level in STUDENT_LEVELS else 0.7 if level == "Mid" else 0.4
        raw = (0.55 * overlap + 0.30 * float(sims[idx]) * 3 + 0.15 * title_fit) if req else (0.45 * float(sims[idx]) * 3 + 0.15 * title_fit)
        score = float(np.clip(raw * level_factor * 100, 5, 99))
        score = round(score, 1)

        reasons: List[str] = []
        if matched:
            reasons.append(f"You already have {len(matched)} of {len(req)} skills this role asks for ({', '.join(matched[:4])}).")
        if title_fit:
            reasons.append(f"Title lines up with your target role ({student.career_goal}).")
        if unverified:
            reasons.append(f"Verify {', '.join(unverified[:3])} in the game assessments to prove them to employers.")
        if missing:
            reasons.append(f"Learning {', '.join(missing[:3])} would raise your match most.")
        if level in ("Mid", "Senior"):
            reasons.append(f"Listed as {level}-level - likely above fresher range.")

        posted = j.posted_at
        if posted is not None and posted.tzinfo is None:
            posted = posted.replace(tzinfo=timezone.utc)
        days_ago = max((now - posted).days, 0) if posted else None

        out.append(
            {
                "id": j.slug,
                "slug": j.slug,
                "source": j.source,
                "title": j.title,
                "company": j.company,
                "company_logo_url": j.company_logo_url,
                "location": j.location,
                "work_mode": j.work_mode,
                "job_type": j.job_type,
                "experience_level": level,
                "category": j.category,
                "description": j.description,
                "requirements": loads_list(j.requirements_json),
                "tech_skills": req,
                "matched_skills": matched,
                "unverified_skills": unverified,
                "missing_skills": missing,
                "salary": salary_info(j, benchmarks),
                "apply_url": j.apply_url,
                "is_direct": bool(j.is_direct),
                "company_info": public_company(match_company(j.company)),
                "apply_via": "Company careers site" if j.is_direct else {"adzuna": "Adzuna (redirects to employer)", "remotive": "Remotive listing"}.get(j.source, j.source),
                "posted_at": posted.isoformat() if posted else None,
                "days_ago": days_ago,
                "match_score": score,
                "readiness": "Ready to apply" if score >= 70 else "Almost there" if score >= 45 else "Stretch goal",
                "reasons": reasons,
            }
        )
    out.sort(key=lambda x: (x["match_score"], -(x["days_ago"] if x["days_ago"] is not None else 999)), reverse=True)
    return out


def market_demand(jobs: Sequence[JobListing], student: Student, skill_rows: Sequence[StudentSkill], top_n: int = 12) -> Dict[str, Any]:
    """Which skills the current job market asks for, and how many of them the student has."""
    pool = [j for j in jobs if (j.experience_level or "Not specified") in STUDENT_LEVELS]
    counter: Counter = Counter()
    for j in pool:
        counter.update(set(loads_list(j.tech_skills_json)))
    mine = {s.lower() for s in loads_list(student.skills_json)} | {r.skill_name.lower() for r in skill_rows}
    verified = {r.skill_name.lower() for r in skill_rows if r.is_verified}
    total = max(len(pool), 1)
    top = [
        {
            "skill": skill,
            "jobs": cnt,
            "percent": round(100 * cnt / total),
            "you_have": skill.lower() in mine,
            "verified": skill.lower() in verified,
        }
        for skill, cnt in counter.most_common(top_n)
    ]
    covered = sum(1 for t in top[:10] if t["you_have"])
    return {
        "jobs_analyzed": len(pool),
        "top_skills": top,
        "coverage_top10": covered,
        "gap_skills": [t["skill"] for t in top if not t["you_have"]][:5],
    }


def external_search_links(student: Student) -> List[Dict[str, str]]:
    """Deep links to boards that forbid scraping / have no public API - the student searches there directly."""
    from urllib.parse import quote, quote_plus

    role = (student.career_goal or "software developer").strip()
    q = f"{role} fresher"
    return [
        {"name": "LinkedIn Jobs", "url": f"https://www.linkedin.com/jobs/search/?keywords={quote(q)}&location=India"},
        {"name": "Naukri", "url": "https://www.naukri.com/" + re.sub(r"[^a-z0-9]+", "-", q.lower()).strip("-") + "-jobs"},
        {"name": "Indeed India", "url": f"https://in.indeed.com/jobs?q={quote_plus(q)}&l=India"},
        {"name": "Unstop Jobs", "url": "https://unstop.com/jobs"},
        {"name": "Unstop Internships", "url": "https://unstop.com/internships"},
    ]
