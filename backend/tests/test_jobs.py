"""Jobs module tests. Provider HTTP is mocked, so no network or API keys are needed."""
import asyncio
from datetime import datetime, timezone

import httpx

from app.main import app
from app.services import job_providers, job_service
from app.services.job_service import (
    detect_experience_level,
    extract_requirements,
    extract_tech_skills,
    strip_html,
)

import pytest


@pytest.fixture(autouse=True)
def _isolated_job_state(test_db_engine, monkeypatch):
    """Tests share one DB: wipe job tables each time and make sure NO test can touch the real network."""
    from sqlalchemy.orm import sessionmaker

    from app.models import JobListing, JobSyncLog, SavedOpportunity

    db = sessionmaker(bind=test_db_engine)()
    try:
        for model in (JobSyncLog, SavedOpportunity, JobListing):
            db.query(model).delete()
        db.commit()
    finally:
        db.close()

    async def _no_board(token, company, client=None):
        return [], "disabled in tests"

    monkeypatch.setattr(job_providers, "fetch_greenhouse", _no_board)
    monkeypatch.setattr(job_providers, "fetch_lever", _no_board)
    yield


ADZUNA_SAMPLE = {
    "results": [
        {
            "id": "1001",
            "title": "Python Developer (Fresher)",
            "company": {"display_name": "Acme Labs"},
            "location": {"display_name": "Bengaluru, Karnataka"},
            "description": "Freshers welcome. Build REST APIs with Python, FastAPI and PostgreSQL. Knowledge of Git and Docker required.",
            "redirect_url": "https://www.adzuna.in/land/ad/1001",
            "created": "2026-12-15T09:00:00Z",
            "salary_min": 400000,
            "salary_max": 600000,
            "salary_is_predicted": "0",
            "category": {"label": "IT Jobs"},
            "contract_time": "full_time",
        },
        {
            "id": "1002",
            "title": "Senior Java Architect",
            "company": {"display_name": "BigCorp"},
            "location": {"display_name": "Mumbai"},
            "description": "10+ years of experience in Java, Spring Boot and Kubernetes.",
            "redirect_url": "https://www.adzuna.in/land/ad/1002",
            "created": "2026-12-10T09:00:00Z",
            "salary_min": 3000000,
            "salary_max": 4000000,
            "salary_is_predicted": "1",
            "category": {"label": "IT Jobs"},
        },
    ]
}
REMOTIVE_SAMPLE = {
    "jobs": [
        {
            "id": 77,
            "url": "https://remotive.com/remote-jobs/software-dev/react-dev-77",
            "title": "React Frontend Developer",
            "company_name": "Pixel Co",
            "company_logo": "https://remotive.com/job/77/logo",
            "category": "Software Development",
            "tags": ["react", "typescript"],
            "job_type": "full_time",
            "publication_date": "2026-12-16T10:00:00",
            "candidate_required_location": "Worldwide",
            "salary": "$30k - $45k",
            "description": "<p>Build UIs.</p><h3>Requirements</h3><ul><li>2 years React</li><li>Strong JavaScript and CSS</li></ul>",
        },
        {
            "id": 78,
            "url": "https://remotive.com/remote-jobs/software-dev/us-only-78",
            "title": "Backend Engineer",
            "company_name": "US Inc",
            "company_logo": "",
            "category": "Software Development",
            "tags": [],
            "job_type": "full_time",
            "publication_date": "2026-12-16T10:00:00",
            "candidate_required_location": "USA Only",
            "salary": "",
            "description": "<p>Python and Django.</p>",
        },
    ]
}


class FakeResponse:
    def __init__(self, payload, status=200):
        self._p, self.status_code = payload, status

    def json(self):
        return self._p

    def raise_for_status(self):
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("err", request=None, response=None)


# ----------------------------- pure functions -----------------------------
def test_skill_extraction_aliases_and_boundaries():
    skills = extract_tech_skills("We use ReactJS, Node.js, Postgres, REST APIs and JavaScript. Java experience a plus. ML models.")
    assert {"React", "Node.js", "PostgreSQL", "REST API", "JavaScript", "Java", "Machine Learning"} <= set(skills)
    # 'Java' must not be produced from 'JavaScript' alone
    assert "Java" not in extract_tech_skills("Only JavaScript here")
    assert "C++" in extract_tech_skills("Strong C++ and Python")


def test_level_and_html_helpers():
    assert detect_experience_level("Python Intern", "") == "Internship"
    assert detect_experience_level("Senior Engineer", "") == "Senior"
    assert detect_experience_level("Developer", "Freshers can apply") == "Fresher"
    assert detect_experience_level("Developer", "5 years of experience") == "Mid"
    assert "Requirements" in strip_html("<h3>Requirements</h3><ul><li>A</li><li>B</li></ul>")
    reqs = extract_requirements(strip_html(REMOTIVE_SAMPLE["jobs"][0]["description"]))
    assert "2 years React" in reqs


def test_salary_labels_never_pretend_estimates_are_listed(test_db_engine):
    from sqlalchemy.orm import sessionmaker

    db = sessionmaker(bind=test_db_engine)()
    try:
        from app.models import JobListing

        listed = JobListing(slug="t-1", source="t", external_id="1", title="Python Developer", salary_min=400000, salary_max=600000, salary_currency="INR")
        predicted = JobListing(slug="t-2", source="t", external_id="2", title="Python Developer", salary_min=500000, salary_max=700000, salary_currency="INR", salary_is_predicted=True)
        none = JobListing(slug="t-3", source="t", external_id="3", title="Python Developer")
        assert job_service.salary_info(listed, {})["kind"] == "listed"
        assert "4L" in job_service.salary_info(listed, {})["text"]
        assert job_service.salary_info(predicted, {})["kind"] == "predicted"
        assert job_service.salary_info(none, {})["kind"] == "undisclosed"
        est = job_service.salary_info(none, {"backend": {"min": 400000.0, "max": 600000.0, "n": 5}})
        assert est["kind"] == "estimated" and "similar roles" in est["note"]
    finally:
        db.close()


# ----------------------------- providers (mocked HTTP) -----------------------------
def test_adzuna_and_remotive_adapters(monkeypatch):
    monkeypatch.setattr(job_providers.settings, "ADZUNA_APP_ID", "id")
    monkeypatch.setattr(job_providers.settings, "ADZUNA_APP_KEY", "key")

    class FakeClient:
        async def get(self, url, params=None):
            return FakeResponse(ADZUNA_SAMPLE if "adzuna" in url else REMOTIVE_SAMPLE)

    jobs, err = asyncio.run(job_providers.fetch_adzuna("python", client=FakeClient()))
    assert not err and len(jobs) == 2 and jobs[0]["salary_currency"] == "INR" and jobs[1]["salary_is_predicted"] is True

    rjobs, rerr = asyncio.run(job_providers.fetch_remotive(categories=("software-dev",), client=FakeClient()))
    assert [j["external_id"] for j in rjobs] == ["77"]  # "USA Only" job dropped for an India-based student
    assert rjobs[0]["company_logo_url"].endswith("/logo")


def test_adzuna_without_keys_is_a_clean_noop(monkeypatch):
    monkeypatch.setattr(job_providers.settings, "ADZUNA_APP_ID", "")
    jobs, err = asyncio.run(job_providers.fetch_adzuna("python"))
    assert jobs == [] and "not configured" in err


# ----------------------------- API flow -----------------------------
def test_jobs_api_end_to_end(test_db_engine, monkeypatch):
    monkeypatch.setattr(job_providers.settings, "ADZUNA_APP_ID", "id")
    monkeypatch.setattr(job_providers.settings, "ADZUNA_APP_KEY", "key")

    async def fake_adzuna(what, where="", page=1, results_per_page=30, client=None):
        return await real_adzuna(what, where, page, results_per_page, client=_FakeClient())

    async def fake_remotive(categories=("software-dev", "data"), limit=100, client=None):
        return await real_remotive(categories=("software-dev",), client=_FakeClient())

    class _FakeClient:
        async def get(self, url, params=None):
            return FakeResponse(ADZUNA_SAMPLE if "adzuna" in url else REMOTIVE_SAMPLE)

    real_adzuna, real_remotive = job_providers.fetch_adzuna, job_providers.fetch_remotive
    monkeypatch.setattr(job_providers, "fetch_adzuna", fake_adzuna)
    monkeypatch.setattr(job_providers, "fetch_remotive", fake_remotive)

    async def _run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
            token = (await c.post("/api/auth/demo")).json()["access_token"]
            h = {"Authorization": f"Bearer {token}"}

            assert (await c.get("/api/jobs")).status_code == 401

            first = (await c.get("/api/jobs", headers=h)).json()
            assert first["sync"]["needs_refresh"] is True and first["jobs"] == []

            refreshed = (await c.post("/api/jobs/refresh", headers=h)).json()
            statuses = {(r["source"], r["status"]) for r in refreshed["report"]}
            assert ("remotive", "ok") in statuses and ("adzuna", "ok") in statuses
            assert refreshed["sync"]["needs_refresh"] is False

            # second refresh hits the cache, not the providers
            again = (await c.post("/api/jobs/refresh", headers=h)).json()
            assert all(r["status"] == "cached" for r in again["report"])

            feed = (await c.get("/api/jobs", headers=h)).json()
            titles = [j["title"] for j in feed["jobs"]]
            assert "Python Developer (Fresher)" in titles and "React Frontend Developer" in titles
            assert "Senior Java Architect" not in titles  # hidden from the default student view
            job = next(j for j in feed["jobs"] if j["title"] == "Python Developer (Fresher)")
            assert job["company"] == "Acme Labs" and job["apply_url"].startswith("https://")
            assert job["salary"]["kind"] == "listed" and "₹" in job["salary"]["text"]
            assert 0 < job["match_score"] <= 99 and job["tech_skills"]
            logo_job = next(j for j in feed["jobs"] if j["source"] == "remotive")
            assert logo_job["company_logo_url"] and logo_job["work_mode"] == "Remote"

            all_levels = (await c.get("/api/jobs?level=all", headers=h)).json()
            assert "Senior Java Architect" in [j["title"] for j in all_levels["jobs"]]

            # tracker + XP
            xp_before = (await c.get("/api/dashboard", headers=h)).json()["student"]["xp_points"]
            r = await c.post(f"/api/jobs/{job['slug']}/track", json={"status": "applied"}, headers=h)
            assert r.status_code == 200 and r.json()["status"] == "applied"
            await c.post(f"/api/jobs/{job['slug']}/track", json={"status": "interview"}, headers=h)
            xp_after = (await c.get("/api/dashboard", headers=h)).json()["student"]["xp_points"]
            assert xp_after == xp_before + 15  # awarded once, not again for 'interview'
            tracker = (await c.get("/api/jobs/tracker", headers=h)).json()
            assert [j["slug"] for j in tracker["columns"]["interview"]] == [job["slug"]]
            assert (await c.post(f"/api/jobs/{job['slug']}/track", json={"status": "bogus"}, headers=h)).status_code == 422

            detail = (await c.get(f"/api/jobs/{job['slug']}", headers=h)).json()
            assert detail["tracked_status"] == "interview"

            market = (await c.get("/api/jobs/market", headers=h)).json()
            assert market["jobs_analyzed"] >= 2 and market["top_skills"]

            assert (await c.get("/api/jobs/does-not-exist", headers=h)).status_code == 404
            assert (await c.post("/api/admin/jobs/refresh", headers=h)).status_code in (401, 403)  # student token rejected

    asyncio.run(_run())


# ----------------------------- companies, direct apply, resume-driven filtering -----------------------------
def test_company_direct_jobs_resume_filter_and_event_maps(test_db_engine, monkeypatch):
    monkeypatch.setattr(job_providers.settings, "ADZUNA_APP_ID", "")  # Adzuna off: prove the company boards work alone

    async def fake_remotive(categories=("software-dev", "data"), limit=100, client=None):
        return [], ""

    async def fake_greenhouse(token, company, client=None):
        if token != "razorpaysoftwareprivatelimited":
            return [], f"Greenhouse board '{token}' not found"
        return [
            {
                "external_id": f"{token}-1", "title": "Backend Engineer (Python, PostgreSQL)", "company": "Razorpay",
                "company_logo_url": "", "location": "Bengaluru", "job_type": "Full-time",
                "description": "Build payment APIs with Python, FastAPI and PostgreSQL. Experience with Docker preferred.",
                "apply_url": "https://job-boards.greenhouse.io/razorpaysoftwareprivatelimited/jobs/1", "category": "Engineering",
                "posted_at": datetime.now(timezone.utc), "salary_min": None, "salary_max": None, "salary_currency": "",
                "salary_text": "", "salary_is_predicted": False, "_direct": True,
            }
        ], ""

    async def fake_lever(token, company, client=None):
        return [], f"Lever site '{token}' not found"

    monkeypatch.setattr(job_providers, "fetch_remotive", fake_remotive)
    monkeypatch.setattr(job_providers, "fetch_greenhouse", fake_greenhouse)
    monkeypatch.setattr(job_providers, "fetch_lever", fake_lever)

    async def _run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as c:
            token = (await c.post("/api/auth/demo")).json()["access_token"]
            h = {"Authorization": f"Bearer {token}"}

            # no resume yet -> resume mode reports it instead of failing
            none = (await c.get("/api/jobs?from_resume=true", headers=h)).json()
            assert none["context"] == {"source": "resume", "available": False}

            up = await c.post("/api/resumes/analyze-text", headers=h, json={"text": "Skills: Python, FastAPI, PostgreSQL, Docker\nBuilt payment APIs with Python and PostgreSQL serving 500+ users.\nEmail a@b.co"})
            assert up.status_code == 200, up.text

            rep = (await c.post("/api/jobs/refresh?from_resume=true", headers=h)).json()
            sources = {(r["source"], r["status"]) for r in rep["report"]}
            assert ("greenhouse", "ok") in sources and ("lever", "error") in sources  # broken boards never break the sync

            feed = (await c.get("/api/jobs?from_resume=true", headers=h)).json()
            assert feed["context"]["available"] and "Python" in feed["context"]["skills"]
            job = feed["jobs"][0]
            assert job["is_direct"] and job["apply_via"] == "Company careers site"
            assert job["company_info"]["name"] == "Razorpay" and job["company_info"]["domain"] == "razorpay.com"
            assert {"Python", "PostgreSQL"} <= set(job["matched_skills"])

            assert (await c.get("/api/jobs?tier=1&direct_only=true", headers=h)).json()["jobs"]
            assert (await c.get("/api/jobs?tier=3", headers=h)).json()["jobs"] == []

            comps = (await c.get("/api/companies?tier=1", headers=h)).json()
            razor = next(x for x in comps["companies"] if x["name"] == "Razorpay")
            assert razor["open_jobs"] == 1 and razor["careers_url"].startswith("https://") and razor["fit_percent"] >= 0
            assert comps["tiers"]["1"]["ctc"].startswith("₹12")
            assert all(1 in x["tiers"] for x in comps["companies"])

            ev = (await c.get("/api/events/recommendations", headers=h)).json()["events"]
            with_map = [e for e in ev if e.get("map")]
            assert with_map and "google.com/maps/dir/?api=1&destination=" in with_map[0]["map"]["directions"]
            assert "origin=" not in with_map[0]["map"]["directions"]  # no origin -> Maps starts at the user's location
            assert all(e["map"] is None for e in ev if e["mode"] == "Online")

    asyncio.run(_run())
