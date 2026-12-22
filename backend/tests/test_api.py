"""Baseline API compatibility tests for EduBridge AI FastAPI backend."""
import asyncio
import fitz
import httpx

from app.main import app


def _create_sample_pdf_bytes() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        (
            "Archit Nadiger\n"
            "Education: B.E. in Information Science and Engineering, VTU\n"
            "Skills: Python, FastAPI, React, PostgreSQL, Scikit-learn, spaCy, PyMuPDF, Docker\n"
            "Projects: EduBridge AI Smart Education Platform\n"
            "Experience: Backend Engineering Intern\n"
            "Links: https://github.com/archit https://linkedin.com/in/archit\n"
        ),
    )
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def test_health_and_demo_flow(test_db_engine):
    async def _run():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            res = await client.get("/api/health")
            assert res.status_code == 200
            assert res.json()["status"] == "ok"

            demo = await client.post("/api/auth/demo")
            assert demo.status_code == 200
            token = demo.json()["access_token"]
            headers = {"Authorization": f"Bearer {token}"}

            dash = await client.get("/api/dashboard", headers=headers)
            assert dash.status_code == 200
            assert "stats" in dash.json()
            assert len(dash.json()["top_internships"]) > 0

    asyncio.run(_run())


def test_register_assessment_resume_and_recommendations(test_db_engine):
    async def _run():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            reg = await client.post(
                "/api/auth/register",
                json={
                    "full_name": "Test Student",
                    "email": "baseline.student@vtu.edu",
                    "password": "password123",
                    "usn": "4BD20IS998",
                    "skills": ["Python", "React"],
                    "interests": ["Machine Learning"],
                    "career_goal": "AI/ML Engineer",
                },
            )
            assert reg.status_code == 201
            headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

            domains_res = await client.get("/api/assessments/domains")
            domains = domains_res.json()["domains"]
            first_domain = domains[0]
            answers = {q["id"]: 0 for q in first_domain["questions"]}
            submit = await client.post(
                "/api/assessments/submit",
                headers=headers,
                json={"domain": first_domain["domain"], "answers": answers},
            )
            assert submit.status_code == 200
            assert "score" in submit.json()

            pdf_bytes = _create_sample_pdf_bytes()
            upload = await client.post(
                "/api/resumes/upload",
                headers=headers,
                files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
            )
            assert upload.status_code == 200
            data = upload.json()
            assert "Python" in data["extracted_skills"]
            assert "PyMuPDF" in data["extracted_skills"]
            # ATS scoring is now a stricter, transparent rubric (contact, evidence, impact...): a bare-bones resume lands mid-range.
            assert 45.0 <= data["ats_score"] <= 100.0
            assert "ats_breakdown" in data["parsed_sections"]

            interns = await client.get("/api/internships/recommendations", headers=headers)
            assert interns.status_code == 200
            assert len(interns.json()["internships"]) >= 3

            projects = await client.get("/api/projects/recommendations", headers=headers)
            assert projects.status_code == 200
            assert len(projects.json()["projects"]) >= 3

            guidance = await client.post(
                "/api/guidance/generate",
                headers=headers,
                json={"platform": "github"},
            )
            assert guidance.status_code == 200
            assert "generated_draft" in guidance.json()

    asyncio.run(_run())
