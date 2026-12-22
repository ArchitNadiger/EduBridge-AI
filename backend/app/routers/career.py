"""Internships, Projects, Technical Events, and Professional Guidance endpoints."""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_student
from ..data.catalog import PROJECT_INDUSTRY_INTEL
from ..database import get_db
from ..models import (
    EventListing,
    InternshipListing,
    ProjectListing,
    SavedOpportunity,
    Student,
    StudentProject,
    StudentSkill,
)
from ..schemas import GuidanceRequest, OpportunitySaveRequest, ProjectProgressRequest
from ..services.ai_service import generate_professional_guidance
from ..services.ml_service import (
    recommend_events,
    recommend_internships,
    recommend_projects,
)
from ..services.skill_profile_service import (
    award_xp_and_streak,
    evaluate_and_unlock_achievements,
    recompute_readiness,
    sync_student_skill_list,
    upsert_student_skill,
)
from .helpers import loads_list

router = APIRouter(prefix="/api", tags=["Career, Internships, Projects & Events"])


@router.get("/internships/recommendations")
def get_internship_recommendations(
    search: str | None = None,
    work_mode: str | None = None,
    category: str | None = None,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    skills = loads_list(current_student.skills_json)
    interests = loads_list(current_student.interests_json)
    skill_rows = db.query(StudentSkill).filter(StudentSkill.student_id == current_student.id).all()
    prof_map = {
        r.skill_name: {
            "is_verified": r.is_verified,
            "assessment_level": r.assessment_level,
            "combined_proficiency": r.combined_proficiency,
        }
        for r in skill_rows
    }

    total_listings = db.query(InternshipListing).count()
    if total_listings > 0:
        db_listings = db.query(InternshipListing).filter(InternshipListing.is_published.is_(True)).all()
        listings_data = [
            {
                "slug": i.slug,
                "title": i.title,
                "company": i.company,
                "description": i.description,
                "required_skills": loads_list(i.required_skills_json),
                "preferred_skills": loads_list(i.preferred_skills_json),
                "eligibility": i.eligibility,
                "location": i.location,
                "work_mode": i.work_mode,
                "duration": i.duration,
                "stipend": i.stipend,
                "deadline": i.deadline,
                "apply_url": i.apply_url,
                "category": i.category,
                "is_demo": i.is_demo,
            }
            for i in db_listings
        ]
    else:
        listings_data = None

    recs = recommend_internships(
        skills=skills,
        interests=interests,
        career_goal=current_student.career_goal,
        skill_proficiencies=prof_map,
        listings=listings_data,
    )

    saved_map = {
        s.item_slug: s.status
        for s in db.query(SavedOpportunity)
        .filter(SavedOpportunity.student_id == current_student.id, SavedOpportunity.opportunity_type == "internship")
        .all()
    }

    filtered = []
    for item in recs:
        if work_mode and work_mode != "All" and item["work_mode"].lower() != work_mode.lower():
            continue
        if category and category != "All" and item["category"].lower() != category.lower():
            continue
        if search:
            q = search.lower()
            if q not in item["title"].lower() and q not in item["company"].lower() and q not in " ".join(item["required_skills"]).lower():
                continue
        filtered.append({**item, "saved_status": saved_map.get(item["slug"])})

    return {"internships": filtered, "profile_skills": skills}


@router.post("/opportunities/save")
def save_or_update_opportunity(
    payload: OpportunitySaveRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    existing = (
        db.query(SavedOpportunity)
        .filter(
            SavedOpportunity.student_id == current_student.id,
            SavedOpportunity.opportunity_type == payload.opportunity_type,
            SavedOpportunity.item_slug == payload.item_slug,
        )
        .first()
    )
    if payload.status == "remove":
        if existing:
            db.delete(existing)
            db.commit()
        return {"status": "removed"}

    if not existing:
        existing = SavedOpportunity(
            student_id=current_student.id,
            opportunity_type=payload.opportunity_type,
            item_slug=payload.item_slug,
            status=payload.status,
        )
        db.add(existing)
    else:
        existing.status = payload.status
    db.commit()
    return {"item_slug": payload.item_slug, "status": existing.status}


@router.get("/projects/recommendations")
def get_project_recommendations(
    difficulty: str | None = None,
    domain: str | None = None,
    company: str | None = None,
    lifecycle: str | None = None,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    skills = loads_list(current_student.skills_json)
    gaps = loads_list(current_student.knowledge_gaps_json)

    db_projects = db.query(ProjectListing).all()
    proj_by_slug = {p.slug: p for p in db_projects}
    listings_data = [
        {
            "slug": p.slug,
            "title": p.title,
            "description": p.description,
            "difficulty": p.difficulty,
            "domain": p.domain,
            "tech_stack": loads_list(p.tech_stack_json),
            "required_skills": loads_list(p.required_skills_json),
            "learning_objectives": loads_list(p.learning_objectives_json),
            "expected_outcome": p.expected_outcome,
            "implementation_steps": loads_list(p.implementation_steps_json),
            "resources": loads_list(p.resources_json),
            "portfolio_value": p.portfolio_value,
            "duration": p.duration,
        }
        for p in db_projects
    ] or None

    recs = recommend_projects(skills, gaps, current_student.career_goal, listings=listings_data)
    progress_rows = {
        sp.project_id: sp
        for sp in db.query(StudentProject).filter(StudentProject.student_id == current_student.id).all()
    }

    domain_filters = [d.strip().lower() for d in (domain or "").split(",") if d.strip() and d.strip().lower() != "all"]

    out = []
    for item in recs:
        intel = PROJECT_INDUSTRY_INTEL.get(item["slug"], {})
        enriched_company = intel.get("company", "Industry Partner")
        enriched_lifecycle = intel.get("lifecycle_stage", "Ongoing")
        enriched_domain_tags = intel.get("domain_tags") or [item.get("domain", "Software")]

        if difficulty and difficulty != "All" and item["difficulty"].lower() != difficulty.lower():
            continue
        if domain_filters:
            searchable = f"{item['domain']} {' '.join(enriched_domain_tags)}".lower()
            if not any(df in searchable for df in domain_filters):
                continue
        if company and company != "All" and enriched_company.lower() != company.lower():
            continue
        if lifecycle and lifecycle != "All" and enriched_lifecycle.lower() != lifecycle.lower():
            continue

        p_row = proj_by_slug.get(item["slug"])
        sp = progress_rows.get(p_row.id) if p_row else None
        out.append(
            {
                **item,
                "company": enriched_company,
                "lifecycle_stage": enriched_lifecycle,
                "domain_tags": enriched_domain_tags,
                "industry_focus": intel.get("industry_focus", item.get("portfolio_value", "")),
                "problem_statement": intel.get("problem_statement", item.get("description", "")),
                "possible_approaches": intel.get("possible_approaches", item.get("learning_objectives", [])),
                "proposed_solution": intel.get("proposed_solution", item.get("expected_outcome", "")),
                "student_progress": {
                    "status": sp.status,
                    "progress_percent": sp.progress_percent,
                    "github_url": sp.github_url,
                    "notes": sp.notes,
                }
                if sp
                else None,
            }
        )
    return {"projects": out, "knowledge_gaps": gaps}


@router.post("/projects/{slug}/progress")
def update_project_progress(
    slug: str,
    payload: ProjectProgressRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    proj = db.query(ProjectListing).filter(ProjectListing.slug == slug).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")

    sp = (
        db.query(StudentProject)
        .filter(StudentProject.student_id == current_student.id, StudentProject.project_id == proj.id)
        .first()
    )
    prev_status = sp.status if sp else None
    if not sp:
        sp = StudentProject(student_id=current_student.id, project_id=proj.id)
        db.add(sp)

    sp.status = payload.status
    sp.progress_percent = 100 if payload.status == "completed" else payload.progress_percent
    sp.github_url = payload.github_url
    sp.notes = payload.notes

    if payload.status == "completed" and prev_status != "completed":
        for skill in loads_list(proj.required_skills_json):
            upsert_student_skill(
                db,
                current_student,
                skill_name=skill,
                source_type="project",
                source_ref=f"Project: {proj.title}",
                evidence_detail=f"Completed real-world project '{proj.title}'.",
                proficiency_signal=78.0,
            )
        sync_student_skill_list(db, current_student)
        award_xp_and_streak(
            db,
            current_student,
            60,
            "project",
            f"Completed project: {proj.title}",
            minutes_spent=30,
            activity_type="project_completed",
        )
        evaluate_and_unlock_achievements(db, current_student)
        recompute_readiness(db, current_student)

    db.commit()
    return {
        "slug": slug,
        "status": sp.status,
        "progress_percent": sp.progress_percent,
        "github_url": sp.github_url,
        "notes": sp.notes,
        "xp_points": current_student.xp_points,
    }


def _map_links(e) -> dict | None:
    """Google Maps links. 'directions' omits the origin on purpose: Maps then starts from the user's current location."""
    if (e.mode or "").lower() == "online" or (e.venue or e.location or "").lower() in ("online", ""):
        return None
    from urllib.parse import quote

    query = ", ".join(x for x in [e.venue or e.location, e.city] if x and x != "Online")
    if e.latitude is not None and e.longitude is not None and e.venue:
        query = f"{e.venue}, {e.city}" if e.city else e.venue
    q = quote(query)
    return {
        "query": query,
        "view": f"https://www.google.com/maps/search/?api=1&query={q}",
        "directions": f"https://www.google.com/maps/dir/?api=1&destination={q}&travelmode=driving",
    }


@router.get("/events/recommendations")
def get_event_recommendations(
    category: str | None = None,
    mode: str | None = None,
    location: str | None = None,
    search: str | None = None,
    include_past: bool = False,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    skills = loads_list(current_student.skills_json)
    interests = loads_list(current_student.interests_json)
    total_events = db.query(EventListing).count()
    if total_events > 0:
        db_events = db.query(EventListing).filter(EventListing.is_published.is_(True)).all()
        student_tokens = {s.lower() for s in (skills + interests)}
        events = []
        for e in db_events:
            tags = loads_list(e.tags_json)
            hits = sum(1 for t in tags if t.lower() in student_tokens)
            events.append(
                {
                    "id": e.slug,
                    "slug": e.slug,
                    "title": e.title,
                    "type": e.category,
                    "category": e.category,
                    "organizer": e.organizer,
                    "date": e.event_date,
                    "event_date": e.event_date,
                    "registration_deadline": e.registration_deadline,
                    "location": e.location,
                    "venue": e.venue or e.location,
                    "city": e.city or "",
                    "latitude": e.latitude,
                    "longitude": e.longitude,
                    "end_date": e.end_date or "",
                    "source_note": e.source_note or "",
                    "map": _map_links(e),
                    "mode": e.mode,
                    "eligibility": e.eligibility,
                    "registration_url": e.registration_url,
                    "tags": tags,
                    "prize": e.prize,
                    "description": e.description,
                    "is_demo": e.is_demo,
                    "is_verified": bool(e.is_verified),
                    "relevance_tag_hits": hits,
                }
            )
        events.sort(key=lambda x: (x["is_demo"], -x["relevance_tag_hits"], x["event_date"] or "9999"))
    else:
        events = recommend_events(skills, interests)

    from datetime import date as _date

    today = _date.today().isoformat()
    for e in events:
        last_day = e.get("end_date") or e.get("event_date") or ""
        e["is_past"] = bool(last_day) and last_day < today

    saved_set = {
        s.item_slug
        for s in db.query(SavedOpportunity)
        .filter(SavedOpportunity.student_id == current_student.id, SavedOpportunity.opportunity_type == "event")
        .all()
    }

    filtered = []
    for e in events:
        if e.get("is_past") and not include_past:
            continue
        if category and category != "All" and e["category"].lower() != category.lower():
            continue
        if mode and mode != "All" and mode.lower() not in e["mode"].lower():
            continue
        if location and location.lower() not in e["location"].lower():
            continue
        if search:
            q = search.lower()
            if q not in e["title"].lower() and q not in e["description"].lower() and q not in e["organizer"].lower():
                continue
        filtered.append({**e, "is_saved": e["slug"] in saved_set})

    return {"events": filtered}


@router.post("/guidance/generate")
async def create_professional_guidance(
    payload: GuidanceRequest,
    current_student: Student = Depends(get_current_student),
):
    skills = loads_list(current_student.skills_json)
    return await generate_professional_guidance(
        student_name=current_student.full_name,
        branch=current_student.branch,
        target_role=payload.target_role or current_student.career_goal,
        skills=skills,
        platform=payload.platform,
        custom_notes=payload.custom_notes,
    )
