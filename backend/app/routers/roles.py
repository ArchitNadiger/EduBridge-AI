"""Career role catalog: public list for registration dropdowns + a 'role hub' bundle connecting a role to
skills, learning resources, projects, certifications, typical companies and job search terms."""
from fastapi import APIRouter, HTTPException, Query

from ..data.catalog import LEARNING_RESOURCES, PROJECTS, ROLE_CATALOG, ROLE_SKILL_MAP
from ..data.companies_catalog import COMPANIES

router = APIRouter(prefix="/api", tags=["Career Roles"])


@router.get("/roles")
def list_roles():
    """Public (used on the registration page): all roles grouped by category."""
    groups: dict = {}
    for name, spec in ROLE_SKILL_MAP.items():
        info = ROLE_CATALOG.get(name) or {}
        cat = info.get("category", "Other")
        groups.setdefault(cat, []).append({"name": name, "summary": info.get("summary", ""), "skills": spec["required"][:4]})
    order = ["Software Engineering", "AI & Data", "Cybersecurity", "Cloud & DevOps", "Networking & Infra", "Quality & Testing", "Product & Design", "Emerging Tech", "Other"]
    ordered = [{"category": c, "roles": sorted(groups[c], key=lambda r: r["name"])} for c in order if c in groups]
    return {"groups": ordered, "total": sum(len(g["roles"]) for g in ordered)}


@router.get("/role-info")
def role_info(name: str = Query(..., min_length=2)):
    spec = ROLE_SKILL_MAP.get(name)
    if not spec:
        raise HTTPException(status_code=404, detail="Unknown role")
    info = ROLE_CATALOG.get(name) or {}
    skills = {s.lower() for s in spec["required"] + spec.get("preferred", [])}
    required = {s.lower() for s in spec["required"]}

    def overlap(items):
        return sum(1 for s in items if s.lower() in skills) + sum(1 for s in items if s.lower() in required)

    resources = sorted(LEARNING_RESOURCES, key=lambda r: overlap(r.get("skills", [])), reverse=True)
    resources = [r for r in resources if overlap(r.get("skills", [])) > 0]
    projects = sorted(PROJECTS, key=lambda p: overlap(p.get("required_skills", [])), reverse=True)
    projects = [p for p in projects if overlap(p.get("required_skills", [])) > 0]
    companies = sorted(COMPANIES, key=lambda c: len(skills & {x.lower() for x in c["skills"]}), reverse=True)

    return {
        "name": name,
        "category": info.get("category", "Other"),
        "summary": info.get("summary", ""),
        "required": spec["required"],
        "preferred": spec.get("preferred", []),
        "tracks": spec.get("tracks", []),
        "certifications": info.get("certifications", []),
        "job_search_term": info.get("search_term", name),
        "counts": {"resources": len(resources), "projects": len(projects)},
        "top_resources": [
            {"title": r["title"], "type": r["resource_type"], "cost": r.get("cost", "Free"), "url": r["url"], "source": r["source"]}
            for r in resources[:8]
        ],
        "top_projects": [{"slug": p["slug"], "title": p["title"], "difficulty": p["difficulty"]} for p in projects[:5]],
        "typical_companies": [{"slug": c["slug"], "name": c["name"], "domain": c["domain"], "tiers": c["tiers"]} for c in companies[:8]],
    }
