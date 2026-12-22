"""End-to-end tests covering all EduBridge AI v2 modules, 6 game modes, and Central Skill Profile."""
import asyncio
import fitz
import httpx

from app.main import app


def _make_pdf(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    raw = doc.tobytes()
    doc.close()
    return raw


def test_full_end_to_end_student_workflow(test_db_engine):
    async def _run():
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://test"
        ) as client:
            # 1. Protected routes reject unauthenticated requests
            unauth = await client.get("/api/dashboard")
            assert unauth.status_code == 401

            # 2. Register & Onboarding
            reg = await client.post(
                "/api/auth/register",
                json={
                    "full_name": "Anushree Shidramani",
                    "email": "anushree.v2@vtu.edu",
                    "password": "strongpassword123",
                    "usn": "4BD20IS025",
                    "branch": "Information Science and Engineering",
                    "semester": 6,
                    "career_goal": "AI/ML Engineer",
                },
            )
            assert reg.status_code == 201
            headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}

            onb = await client.post(
                "/api/onboarding",
                headers=headers,
                json={
                    "college": "BIET Davangere",
                    "branch": "Information Science and Engineering",
                    "degree": "B.E.",
                    "semester": 6,
                    "graduation_year": 2027,
                    "career_goal": "AI/ML Engineer",
                    "target_roles": ["AI/ML Engineer"],
                    "preferred_languages": ["Python", "SQL"],
                    "skills": ["Python", "SQL"],
                    "interests": ["Machine Learning", "NLP"],
                    "learning_goals": "Build ML and NLP systems",
                    "proficiency_levels": {"Python": "Intermediate", "SQL": "Beginner"},
                },
            )
            assert onb.status_code == 200
            skill_profile = onb.json()["skill_profile"]
            assert skill_profile["total_skills"] >= 2
            # Self-reported skills are never marked verified
            assert skill_profile["verified_count"] == 0

            # 3. Resume validation, scanned PDF detection, and skill review workflow
            bad_file = await client.post(
                "/api/resumes/upload",
                headers=headers,
                files={"file": ("notes.txt", b"hello world", "text/plain")},
            )
            assert bad_file.status_code == 400

            scanned_pdf = _make_pdf("")
            scanned_res = await client.post(
                "/api/resumes/upload",
                headers=headers,
                files={"file": ("scanned.pdf", scanned_pdf, "application/pdf")},
            )
            assert scanned_res.status_code == 422
            assert "scanned" in scanned_res.json()["detail"].lower()

            valid_pdf = _make_pdf(
                "Anushree Shidramani\n"
                "Education: B.E. ISE, BIET Davangere\n"
                "Skills: Python, Pandas, NumPy, Scikit-learn, Docker, Git\n"
                "Projects: Student Analytics Engine\n"
                "Experience: ML Research Intern\n"
                "Links: https://github.com/anushree https://linkedin.com/in/anushree\n"
            )
            up = await client.post(
                "/api/resumes/upload",
                headers=headers,
                files={"file": ("resume.pdf", valid_pdf, "application/pdf")},
            )
            assert up.status_code == 200
            up_data = up.json()
            resume_id = up_data["resume_id"]
            assert "Pandas" in up_data["extracted_skills"]
            assert "Scikit-learn" in up_data["extracted_skills"]

            # Confirm extracted skills into Central Student Skill Profile
            confirm = await client.post(
                f"/api/resumes/{resume_id}/confirm-skills",
                headers=headers,
                json={
                    "confirmed_skills": ["Pandas", "NumPy", "Scikit-learn", "Docker"],
                    "rejected_skills": [],
                    "custom_skills": [],
                },
            )
            assert confirm.status_code == 200
            assert "Pandas" in confirm.json()["merged_profile_skills"]

            # Resume-extracted skills MUST still remain unverified
            sp_after_resume = (await client.get("/api/skills/profile", headers=headers)).json()
            assert sp_after_resume["resume_unverified_count"] >= 4
            assert sp_after_resume["verified_count"] == 0

            # 4. Roadmap & Resources
            rms = (await client.get("/api/roadmaps", headers=headers)).json()["roadmaps"]
            assert len(rms) >= 1
            first_topic = rms[0]["topics"][0]
            topic_detail = await client.get(f"/api/roadmaps/topics/{first_topic['id']}", headers=headers)
            assert topic_detail.status_code == 200

            resources = (await client.get("/api/resources", headers=headers)).json()["resources"]
            assert len(resources) >= 5
            res_toggle = await client.post(
                f"/api/resources/{resources[0]['id']}/toggle",
                headers=headers,
                json={"is_saved": True, "is_completed": True},
            )
            assert res_toggle.status_code == 200
            assert res_toggle.json()["is_completed"] is True

            # 5. All Six Distinct Game Modes
            overview = (await client.get("/api/games/overview", headers=headers)).json()["games"]
            assert len(overview) == 10  # six originals + Pattern Cracker, Big-O Duel, Output Oracle, Threat Hunter

            # Game 1: Knowledge Quest (intentional 1 wrong answer to trigger remedial roadmap + gap)
            kq_ch = (await client.get("/api/games/knowledge_quest/challenges", headers=headers)).json()["challenges"]
            kq_sub = await client.post(
                "/api/games/submit",
                headers=headers,
                json={
                    "game_type": "knowledge_quest",
                    "total_time_seconds": 45,
                    "responses": [
                        {"challenge_key": kq_ch[0]["challenge_key"], "selected_index": 0, "time_spent_seconds": 15},
                        {"challenge_key": kq_ch[1]["challenge_key"], "selected_index": 0, "time_spent_seconds": 15},  # wrong (correct is 1)
                    ],
                },
            )
            assert kq_sub.status_code == 200
            assert kq_sub.json()["score"] == 50.0
            assert len(kq_sub.json()["weak_topics"]) == 1
            assert kq_sub.json()["remedial_roadmap"] is not None

            # Game 2: Match the Master
            mm_ch = (await client.get("/api/games/match_master/challenges", headers=headers)).json()["challenges"]
            mm_sub = await client.post(
                "/api/games/submit",
                headers=headers,
                json={
                    "game_type": "match_master",
                    "total_time_seconds": 30,
                    "responses": [
                        {
                            "challenge_key": mm_ch[0]["challenge_key"],
                            "pairs": {"L1": "R2", "L2": "R4", "L3": "R3", "L4": "R5", "L5": "R1"},
                            "time_spent_seconds": 30,
                        }
                    ],
                },
            )
            assert mm_sub.status_code == 200
            assert mm_sub.json()["score"] == 100.0

            # Game 3: Debugging Challenge
            dbg_ch = (await client.get("/api/games/debugging/challenges", headers=headers)).json()["challenges"]
            dbg_sub = await client.post(
                "/api/games/submit",
                headers=headers,
                json={
                    "game_type": "debugging",
                    "total_time_seconds": 40,
                    "responses": [
                        {
                            "challenge_key": dbg_ch[0]["challenge_key"],
                            "selected_line": 3,
                            "fixed_code": "for i in range(1, n + 1):",
                            "time_spent_seconds": 40,
                        }
                    ],
                },
            )
            assert dbg_sub.status_code == 200
            assert dbg_sub.json()["score"] == 100.0

            # Game 4: Brain Sprint
            bs_ch = (await client.get("/api/games/brain_sprint/challenges", headers=headers)).json()["challenges"]
            bs_sub = await client.post(
                "/api/games/submit",
                headers=headers,
                json={
                    "game_type": "brain_sprint",
                    "total_time_seconds": 25,
                    "responses": [
                        {"challenge_key": bs_ch[0]["challenge_key"], "selected_index": 0, "time_spent_seconds": 10},
                        {"challenge_key": bs_ch[1]["challenge_key"], "selected_index": 1, "time_spent_seconds": 10},
                    ],
                },
            )
            assert bs_sub.status_code == 200
            assert bs_sub.json()["score"] == 100.0

            # Game 5: Escape the Code
            esc_ch = (await client.get("/api/games/escape_code/challenges", headers=headers)).json()["challenges"]
            esc_sub = await client.post(
                "/api/games/submit",
                headers=headers,
                json={
                    "game_type": "escape_code",
                    "total_time_seconds": 55,
                    "responses": [
                        {"challenge_key": esc_ch[0]["challenge_key"], "answer": "16"},
                        {"challenge_key": esc_ch[1]["challenge_key"], "answer": "C"},
                        {"challenge_key": esc_ch[2]["challenge_key"], "answer": "DISTINCT"},
                        {"challenge_key": esc_ch[3]["challenge_key"], "answer": "BFS"},
                    ],
                },
            )
            assert esc_sub.status_code == 200
            assert esc_sub.json()["score"] == 100.0

            # Game 6: Code Builder
            cb_ch = (await client.get("/api/games/code_builder/challenges", headers=headers)).json()["challenges"]
            cb_sub = await client.post(
                "/api/games/submit",
                headers=headers,
                json={
                    "game_type": "code_builder",
                    "total_time_seconds": 35,
                    "responses": [
                        {
                            "challenge_key": cb_ch[0]["challenge_key"],
                            "ordered_ids": ["b1", "b2", "b3", "b4", "b5"],
                        }
                    ],
                },
            )
            assert cb_sub.status_code == 200
            assert cb_sub.json()["score"] == 100.0

            # 6. Verify Central Skill Profile now shows verified skills from assessments!
            sp_final = (await client.get("/api/skills/profile", headers=headers)).json()
            assert sp_final["verified_count"] >= 1

            # 7. Knowledge-Gap Report, Internships, Projects, Events, Analytics, Achievements
            gaps = (await client.get("/api/knowledge-gaps", headers=headers)).json()
            assert len(gaps["topic_breakdown"]) >= 4

            interns = (await client.get("/api/internships/recommendations", headers=headers)).json()["internships"]
            assert len(interns) >= 3
            assert "reasons" in interns[0]

            projects = (await client.get("/api/projects/recommendations", headers=headers)).json()["projects"]
            proj_done = await client.post(
                f"/api/projects/{projects[0]['slug']}/progress",
                headers=headers,
                json={"status": "completed", "progress_percent": 100, "github_url": "https://github.com/example/proj"},
            )
            assert proj_done.status_code == 200

            events = (await client.get("/api/events/recommendations?category=Hackathon", headers=headers)).json()["events"]
            assert len(events) >= 1
            # Real listings now sort first; every card must still say whether it is a demo or a real listing.
            assert all("is_demo" in e for e in events) and any(e["is_demo"] is False for e in events)

            analytics = (await client.get("/api/analytics", headers=headers)).json()
            assert analytics["summary"]["game_attempts"] == 6
            assert len(analytics["assessment_history"]) == 6

            ach = (await client.get("/api/achievements", headers=headers)).json()
            unlocked_codes = {a["code"] for a in ach["achievements"] if a["unlocked"]}
            assert "first_assessment" in unlocked_codes
            assert "game_explorer" in unlocked_codes
            assert "bug_hunter" in unlocked_codes
            assert "escape_artist" in unlocked_codes

            dash = (await client.get("/api/dashboard", headers=headers)).json()
            assert dash["stats"]["assessments_completed"] == 6
            assert dash["stats"]["xp_points"] > 200

            # 8. Delete uploaded resume securely
            del_res = await client.delete(f"/api/resumes/{resume_id}", headers=headers)
            assert del_res.status_code == 200

    asyncio.run(_run())
