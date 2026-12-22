"""Job Board: real, current job openings matched to the student's Central Skill Profile."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth import get_current_admin, get_current_student
from ..database import get_db
from ..models import AdminUser, JobListing, JobSyncLog, SavedOpportunity, Student, StudentSkill
from ..data.companies_catalog import COMPANIES, TIER_INFO
from ..services import job_providers
from ..services.resume_service import latest_resume_context
from ..services.job_service import (
    STUDENT_LEVELS,
    build_queries,
    external_search_links,
    market_demand,
    match_company,
    public_company,
    refresh_company,
    rank_jobs,
    refresh_jobs,
    salary_benchmarks,
    sync_status,
)
from .helpers import loads_list
from ..services.skill_profile_service import award_xp_and_streak, evaluate_and_unlock_achievements

router = APIRouter(prefix="/api", tags=["Job Board"])

TRACK_STATUSES = {"saved", "applied", "interview", "offer", "rejected", "remove"}


class JobTrackRequest(BaseModel):
    status: str = "saved"


def _skill_rows(db: Session, student: Student):
    return db.query(StudentSkill).filter(StudentSkill.student_id == student.id).all()


def _active_jobs(db: Session):
    return db.query(JobListing).filter(JobListing.is_active.is_(True)).all()


def _tracked_map(db: Session, student: Student) -> dict:
    return {
        s.item_slug: s.status
        for s in db.query(SavedOpportunity).filter(
            SavedOpportunity.student_id == student.id, SavedOpportunity.opportunity_type == "job"
        )
    }


@router.get("/jobs")
def list_jobs(
    search: Optional[str] = None,
    work_mode: Optional[str] = None,
    level: str = Query("student", description="student | all | Internship | Fresher | Entry | Mid | Senior"),
    source: Optional[str] = None,
    min_match: float = Query(0, ge=0, le=100),
    posted_within_days: Optional[int] = Query(None, ge=1, le=120),
    from_resume: bool = Query(False, description="Rank and filter using the skills found in the student's latest resume"),
    tier: Optional[int] = Query(None, ge=1, le=3, description="Only companies that recruit from this campus tier"),
    company: Optional[str] = Query(None, description="Company slug from /api/companies"),
    direct_only: bool = Query(False, description="Only jobs that apply on the employer's own site"),
    limit: int = Query(40, ge=1, le=100),
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    skill_rows = _skill_rows(db, student)
    context = None
    extra_skills, extra_roles = [], []
    if from_resume:
        ctx = latest_resume_context(db, student)
        if ctx:
            extra_skills = ctx["skills"]
            extra_roles = [r["role"] for r in ctx["best_fit_roles"][:3]]
            context = {"source": "resume", "available": True, "filename": ctx["filename"], "skills": extra_skills[:14], "roles": ctx["best_fit_roles"][:3]}
        else:
            context = {"source": "resume", "available": False}
    queries = build_queries(student, skill_rows, extra_roles, extra_skills)
    jobs = _active_jobs(db)

    if level == "student":
        jobs = [j for j in jobs if (j.experience_level or "Not specified") in STUDENT_LEVELS]
    elif level != "all":
        jobs = [j for j in jobs if j.experience_level == level]
    if source and source != "All":
        jobs = [j for j in jobs if j.source == source.lower()]

    ranked = rank_jobs(jobs, student, skill_rows, salary_benchmarks(db), extra_skills, extra_roles)
    tracked = _tracked_map(db, student)

    out = []
    q = (search or "").lower().strip()
    resume_skill_set = {s.lower() for s in extra_skills}
    for item in ranked:
        if context and context.get("available") and not ({s.lower() for s in item["matched_skills"]} & resume_skill_set):
            continue  # resume mode: only jobs that use at least one skill from the resume
        ci = item["company_info"]
        if tier and not (ci and tier in ci["tiers"]):
            continue
        if company and not (ci and ci["slug"] == company):
            continue
        if direct_only and not item["is_direct"]:
            continue
        if work_mode and work_mode != "All" and item["work_mode"].lower() != work_mode.lower():
            continue
        if item["match_score"] < min_match:
            continue
        if posted_within_days and (item["days_ago"] is None or item["days_ago"] > posted_within_days):
            continue
        if q and q not in f"{item['title']} {item['company']} {' '.join(item['tech_skills'])}".lower():
            continue
        out.append({**item, "tracked_status": tracked.get(item["slug"])})
        if len(out) >= limit:
            break

    return {
        "jobs": out,
        "total_active": len(jobs),
        "queries": queries,
        "context": context,
        "sync": sync_status(db, queries),
        "external_links": external_search_links(student),
    }


@router.post("/jobs/refresh")
async def refresh_student_jobs(
    force: bool = False,
    from_resume: bool = False,
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    extra_skills, extra_roles = [], []
    if from_resume:
        ctx = latest_resume_context(db, student)
        if ctx:
            extra_skills, extra_roles = ctx["skills"], [r["role"] for r in ctx["best_fit_roles"][:3]]
    queries = build_queries(student, _skill_rows(db, student), extra_roles, extra_skills)
    result = await refresh_jobs(db, queries, force=force)
    return {**result, "sync": sync_status(db, queries)}


@router.get("/jobs/market")
def job_market(db: Session = Depends(get_db), student: Student = Depends(get_current_student)):
    return market_demand(_active_jobs(db), student, _skill_rows(db, student))


@router.get("/jobs/tracker")
def job_tracker(db: Session = Depends(get_db), student: Student = Depends(get_current_student)):
    tracked = _tracked_map(db, student)
    if not tracked:
        return {"columns": {k: [] for k in ("saved", "applied", "interview", "offer", "rejected")}}
    jobs = db.query(JobListing).filter(JobListing.slug.in_(list(tracked.keys()))).all()
    ranked = {r["slug"]: r for r in rank_jobs(jobs, student, _skill_rows(db, student), salary_benchmarks(db))}
    columns = {k: [] for k in ("saved", "applied", "interview", "offer", "rejected")}
    for slug, status in tracked.items():
        if slug in ranked and status in columns:
            columns[status].append({**ranked[slug], "tracked_status": status})
    return {"columns": columns}


@router.get("/jobs/{slug}")
def job_detail(slug: str, db: Session = Depends(get_db), student: Student = Depends(get_current_student)):
    job = db.query(JobListing).filter(JobListing.slug == slug).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    ranked = rank_jobs([job], student, _skill_rows(db, student), salary_benchmarks(db))[0]
    return {**ranked, "tracked_status": _tracked_map(db, student).get(slug), "is_active": bool(job.is_active)}


@router.post("/jobs/{slug}/track")
def track_job(
    slug: str,
    payload: JobTrackRequest,
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    if payload.status not in TRACK_STATUSES:
        raise HTTPException(status_code=422, detail=f"status must be one of {sorted(TRACK_STATUSES)}")
    job = db.query(JobListing).filter(JobListing.slug == slug).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    row = (
        db.query(SavedOpportunity)
        .filter_by(student_id=student.id, opportunity_type="job", item_slug=slug)
        .first()
    )
    if payload.status == "remove":
        if row:
            db.delete(row)
            db.commit()
        return {"slug": slug, "status": None}

    first_application = payload.status == "applied" and (row is None or row.status in (None, "saved"))
    if row is None:
        row = SavedOpportunity(student_id=student.id, opportunity_type="job", item_slug=slug, status=payload.status)
        db.add(row)
    else:
        row.status = payload.status

    if first_application:
        award_xp_and_streak(db, student, 15, "career", f"Applied to {job.title} at {job.company}", minutes_spent=15, activity_type="job_applied")
        evaluate_and_unlock_achievements(db, student)
    db.commit()
    return {"slug": slug, "status": row.status, "xp_points": student.xp_points}


# ------------------------------ Companies (campus-tier catalog) ------------------------------
def _company_cards(db: Session, student: Student, tier: Optional[int], sector: Optional[str], search: Optional[str]):
    open_counts: dict = {}
    for j in _active_jobs(db):
        c = match_company(j.company)
        if c:
            open_counts[c["slug"]] = open_counts.get(c["slug"], 0) + 1
    mine = {s.lower() for s in loads_list(student.skills_json)} | {r.skill_name.lower() for r in _skill_rows(db, student)}
    q = (search or "").lower().strip()
    cards = []
    for c in COMPANIES:
        if tier and tier not in c["tiers"]:
            continue
        if sector and sector != "All" and c["sector"] != sector:
            continue
        if q and q not in f"{c['name']} {c['sector']} {c['notes']}".lower():
            continue
        need = {s.lower() for s in c["skills"]}
        hit = sorted(need & mine)
        cards.append(
            {
                **c,
                "ctc_by_tier": {t: TIER_INFO[t]["ctc"] for t in c["tiers"]},
                "open_jobs": open_counts.get(c["slug"], 0),
                "fit_percent": round(100 * len(hit) / len(need)) if need else 0,
                "matching_skills": [s for s in c["skills"] if s.lower() in hit],
            }
        )
    return cards


@router.get("/companies")
def list_companies(
    tier: Optional[int] = Query(None, ge=1, le=3),
    sector: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    cards = _company_cards(db, student, tier, sector, search)
    return {
        "tiers": {str(k): v for k, v in TIER_INFO.items()},
        "sectors": sorted({c["sector"] for c in COMPANIES}),
        "companies": cards,
        "total": len(cards),
    }


@router.post("/companies/{slug}/refresh")
async def refresh_one_company(
    slug: str,
    force: bool = False,
    db: Session = Depends(get_db),
    student: Student = Depends(get_current_student),
):
    comp = next((c for c in COMPANIES if c["slug"] == slug), None)
    if not comp:
        raise HTTPException(status_code=404, detail="Company not found")
    return await refresh_company(db, comp, force=force)


# ------------------------------ Admin ------------------------------
@router.get("/admin/jobs/stats")
def admin_job_stats(db: Session = Depends(get_db), admin: AdminUser = Depends(get_current_admin)):
    by_source = dict(
        db.query(JobListing.source, func.count(JobListing.id)).filter(JobListing.is_active.is_(True)).group_by(JobListing.source).all()
    )
    logs = db.query(JobSyncLog).order_by(JobSyncLog.fetched_at.desc()).limit(15).all()
    return {
        "active_by_source": by_source,
        "adzuna_configured": job_providers.adzuna_enabled(),
        "recent_syncs": [
            {"source": l.source, "query": l.query_key, "at": l.fetched_at.isoformat(), "count": l.result_count, "status": l.status, "error": l.error}
            for l in logs
        ],
    }


@router.post("/admin/jobs/refresh")
async def admin_refresh_jobs(
    queries: Optional[str] = Query(None, description="comma-separated search phrases; default: common student roles"),
    db: Session = Depends(get_db),
    admin: AdminUser = Depends(get_current_admin),
):
    qs = [q.strip() for q in (queries or "python developer fresher,full stack developer fresher,machine learning engineer fresher").split(",") if q.strip()]
    return await refresh_jobs(db, qs[:6], force=True)
