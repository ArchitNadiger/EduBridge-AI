"""Integrity tests for the big data catalogs and the features built on them."""
import asyncio
import re
from collections import Counter

import httpx

from app.data.catalog import (
    LEARNING_RESOURCES, PROJECTS, PROJECT_INDUSTRY_INTEL, ROLE_CATALOG, ROLE_SKILL_MAP, SKILL_CATEGORIES, TECH_EVENTS,
)
from app.data.companies_catalog import COMPANIES, COMPANY_BOARDS
from app.data.game_challenges import GAME_CHALLENGES_SEED, GAME_TYPES_META
from app.main import app
from app.services import game_service
from app.services.admin_service import validate_challenge_structure
from app.services.job_service import match_company
from app.services.resume_service import analyze_resume_skill_gaps, ats_breakdown, extract_skills_nlp, rank_roles_for_skills
from app.services.skill_normalizer import canonicalize, find_skills


def test_roles_are_rich_and_consistent():
    assert len(ROLE_SKILL_MAP) >= 60
    for name, spec in ROLE_SKILL_MAP.items():
        assert len(spec["required"]) >= 4, name
        assert len(spec["tracks"]) >= 4, name
        bad = [s for s in spec["required"] + spec["preferred"] if s not in SKILL_CATEGORIES]
        assert not bad, (name, bad)
        assert name in ROLE_CATALOG
    cyber = [n for n, r in ROLE_CATALOG.items() if r and r["category"] == "Cybersecurity"]
    assert len(cyber) >= 12


def test_resources_wide_and_valid():
    assert len(LEARNING_RESOURCES) >= 250
    urls = [r["url"] for r in LEARNING_RESOURCES]
    assert len(urls) == len(set(urls)), "duplicate resource URLs"
    assert all(u.startswith(("https://", "http://flaws.cloud")) for u in urls)
    types = Counter(r["resource_type"] for r in LEARNING_RESOURCES)
    assert types["Certification"] >= 25 and types["Video Channel"] >= 20
    titles = " ".join(r["title"].lower() for r in LEARNING_RESOURCES)
    for must in ("antigravity", "claude", "tryhackme", "portswigger", "security+", "python", "c++", "java"):
        assert must in titles, must


def test_companies_cover_requested_tiers():
    names = {c["name"] for c in COMPANIES}
    for expected in ("Google", "Goldman Sachs", "Flipkart", "Dell Technologies", "Deloitte", "TCS", "Zoho", "HCLTech", "Coforge"):
        assert expected in names, expected
    assert {1, 2, 3} == {t for c in COMPANIES for t in c["tiers"]}
    assert all(c["careers_url"].startswith("https://") and c["domain"] for c in COMPANIES)
    assert match_company("Tata Consultancy Services Limited")["name"] == "TCS"
    assert match_company("JPMorgan Chase & Co.")["name"] == "JPMorgan Chase"
    assert match_company("Sapient Razorfish") is None  # no accidental SAP match
    assert any(b["verified"] for b in COMPANY_BOARDS)


def test_projects_events_and_games_catalogs():
    assert len(PROJECTS) >= 50
    stages = Counter(PROJECT_INDUSTRY_INTEL[p["slug"]]["lifecycle_stage"] for p in PROJECTS)
    assert {"Completed", "Ongoing", "Future"} <= set(stages)
    domains = " ".join(p["domain"] for p in PROJECTS)
    assert "Cybersecurity" in domains and "Generative AI" in domains
    assert len({e["slug"] for e in TECH_EVENTS}) == len(TECH_EVENTS)
    assert any(e.get("latitude") for e in TECH_EVENTS)
    assert len(GAME_TYPES_META) == 10
    keys = [c["challenge_key"] for c in GAME_CHALLENGES_SEED]
    assert len(keys) == len(set(keys))
    for c in GAME_CHALLENGES_SEED:
        validate_challenge_structure(c["game_type"], c["payload"], c["solution"])


def test_new_game_evaluators():
    from app.models import GameChallenge
    import json

    th = [c for c in GAME_CHALLENGES_SEED if c["game_type"] == "threat_hunter"][0]
    ch = GameChallenge(challenge_key="x", game_type="threat_hunter", solution_json=json.dumps(th["solution"]))
    ok = game_service._evaluate_single_challenge(ch, {"selected_line": th["solution"]["vuln_line"], "selected_index": th["solution"]["correct_index"]})
    half = game_service._evaluate_single_challenge(ch, {"selected_line": th["solution"]["vuln_line"], "selected_index": 99})
    assert ok["is_correct"] and half["partial_ratio"] == 0.5 and not half["is_correct"]
    oo = [c for c in GAME_CHALLENGES_SEED if c["game_type"] == "output_oracle"][0]
    ch2 = GameChallenge(challenge_key="y", game_type="output_oracle", solution_json=json.dumps(oo["solution"]))
    assert game_service._evaluate_single_challenge(ch2, {"answer": oo["solution"]["accepted_answers"][0]})["is_correct"]


def test_normalizer_and_resume_logic():
    assert canonicalize("reactjs") == "React" and canonicalize("Postgres") == "PostgreSQL" and canonicalize("k8s") == "Kubernetes"
    assert "Java" not in find_skills("Only JavaScript here") and "C" in find_skills("Skills: C, C++, Java")
    text = "Built a phishing detector with Python and Scikit-learn reaching 92% accuracy on 5k emails. Automated Nmap scans, cutting triage time by 35%. Email a@b.co phone 9876543210 github linkedin"
    skills = extract_skills_nlp(text)
    assert {"Python", "Scikit-learn", "Nmap"} <= set(skills)
    bd = ats_breakdown(text, skills)
    assert bd["components"]["contact"]["points"] >= 12 and bd["components"]["impact"]["points"] > 0
    assert ats_breakdown("Python Java SQL", ["Python", "Java", "SQL"])["total"] < bd["total"]
    gaps = analyze_resume_skill_gaps(["Python", "Nmap", "Linux", "Computer Networks"], [], "Cyber Security Analyst")
    assert gaps["role_fit_percent"] > 0 and gaps["next_actions"] and gaps["best_fit_roles"]
    assert rank_roles_for_skills(["Python", "SQL", "Pandas", "Statistics", "Scikit-learn", "Machine Learning"])[0]["fit_percent"] > 40


def test_roles_api_and_registration_validation(test_db_engine):
    async def _run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
            roles = (await c.get("/api/roles")).json()
            assert roles["total"] >= 60 and any(g["category"] == "Cybersecurity" for g in roles["groups"])
            info = (await c.get("/api/role-info", params={"name": "Penetration Tester / Ethical Hacker"})).json()
            assert info["certifications"] and info["top_resources"] and info["typical_companies"]
            assert (await c.get("/api/role-info", params={"name": "Nope"})).status_code == 404
            bad = await c.post("/api/auth/register", json={"full_name": "A B", "email": "a@b.co", "password": "password123", "usn": "4BD20IS991", "career_goal": "Wizard"})
            assert bad.status_code == 422

    asyncio.run(_run())
