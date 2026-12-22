"""Idempotent database seed loader for curated catalogs, games, and demo student."""
import json
from sqlalchemy.orm import Session

from ..auth import hash_password
from ..models import (
    Achievement,
    EventListing,
    GameChallenge,
    InternshipListing,
    LearningRoadmap,
    LearningResource,
    PlatformSetting,
    ProjectListing,
    QuizQuestion,
    RoadmapTopic,
    Student,
)
from ..services.skill_profile_service import bootstrap_skills_from_profile
from .catalog import (
    ACHIEVEMENT_DEFINITIONS,
    ASSESSMENT_BANK,
    INTERNSHIPS,
    LEARNING_RESOURCES,
    PROJECTS,
    TECH_EVENTS,
)
from .game_challenges import GAME_CHALLENGES_SEED


def seed_all_catalogs(db: Session) -> None:
    """Insert or update curated catalog tables idempotently without touching student data."""
    # Game Challenges
    existing_keys = {row.challenge_key for row in db.query(GameChallenge.challenge_key).all()}
    for item in GAME_CHALLENGES_SEED:
        if item["challenge_key"] not in existing_keys:
            db.add(
                GameChallenge(
                    challenge_key=item["challenge_key"],
                    game_type=item["game_type"],
                    subject=item["subject"],
                    topic=item["topic"],
                    subtopic=item["subtopic"],
                    difficulty=item["difficulty"],
                    learning_objective=item["learning_objective"],
                    xp_reward=item["xp_reward"],
                    level_number=item["level_number"],
                    payload_json=json.dumps(item["payload"]),
                    solution_json=json.dumps(item["solution"]),
                    explanation=item["explanation"],
                    hint=item["hint"],
                    generated_by="Curated Bank",
                )
            )

    # Learning Resources
    existing_res = {row.slug for row in db.query(LearningResource.slug).all()}
    for r in LEARNING_RESOURCES:
        if r["slug"] not in existing_res:
            db.add(
                LearningResource(
                    slug=r["slug"],
                    title=r["title"],
                    topic=r["topic"],
                    subject=r["subject"],
                    resource_type=r["resource_type"],
                    description=r["description"],
                    difficulty=r["difficulty"],
                    source=r["source"],
                    url=r["url"],
                    cost=r.get("cost", "Free"),
                    skills_json=json.dumps(r["skills"]),
                )
            )

    # Internships
    existing_ints = {row.slug for row in db.query(InternshipListing.slug).all()}
    for i in INTERNSHIPS:
        if i["slug"] not in existing_ints:
            db.add(
                InternshipListing(
                    slug=i["slug"],
                    title=i["title"],
                    company=i["company"],
                    description=i["description"],
                    required_skills_json=json.dumps(i["required_skills"]),
                    preferred_skills_json=json.dumps(i.get("preferred_skills", [])),
                    eligibility=i.get("eligibility", "Engineering Students"),
                    location=i["location"],
                    work_mode=i.get("work_mode", "Hybrid"),
                    duration=i["duration"],
                    stipend=i["stipend"],
                    deadline=i.get("deadline", "Sample Listing"),
                    apply_url=i.get("apply_url", ""),
                    category=i.get("category", "Engineering"),
                    is_demo=i.get("is_demo", True),
                )
            )

    # Projects
    existing_projs = {row.slug for row in db.query(ProjectListing.slug).all()}
    for p in PROJECTS:
        if p["slug"] not in existing_projs:
            db.add(
                ProjectListing(
                    slug=p["slug"],
                    title=p["title"],
                    description=p["description"],
                    difficulty=p["difficulty"],
                    domain=p["domain"],
                    tech_stack_json=json.dumps(p["tech_stack"]),
                    required_skills_json=json.dumps(p["required_skills"]),
                    learning_objectives_json=json.dumps(p["learning_objectives"]),
                    expected_outcome=p["expected_outcome"],
                    implementation_steps_json=json.dumps(p["implementation_steps"]),
                    resources_json=json.dumps(p["resources"]),
                    portfolio_value=p["portfolio_value"],
                    duration=p["duration"],
                )
            )

    # Events
    existing_evts = {row.slug for row in db.query(EventListing.slug).all()}
    for e in TECH_EVENTS:
        if e["slug"] not in existing_evts:
            db.add(
                EventListing(
                    slug=e["slug"],
                    title=e["title"],
                    organizer=e["organizer"],
                    description=e["description"],
                    event_date=e["event_date"],
                    registration_deadline=e["registration_deadline"],
                    location=e["location"],
                    venue=e.get("venue", ""),
                    city=e.get("city", ""),
                    latitude=e.get("latitude"),
                    longitude=e.get("longitude"),
                    end_date=e.get("end_date", ""),
                    source_note=e.get("source_note", ""),
                    mode=e["mode"],
                    eligibility=e["eligibility"],
                    registration_url=e.get("registration_url", ""),
                    category=e["category"],
                    tags_json=json.dumps(e["tags"]),
                    prize=e["prize"],
                    is_demo=e.get("is_demo", True),
                )
            )

    # Achievements
    existing_ach = {row.code for row in db.query(Achievement.code).all()}
    for a in ACHIEVEMENT_DEFINITIONS:
        if a["code"] not in existing_ach:
            db.add(
                Achievement(
                    code=a["code"],
                    title=a["title"],
                    description=a["description"],
                    icon=a["icon"],
                    xp_bonus=a["xp_bonus"],
                    category=a["category"],
                    criteria_text=a["criteria_text"],
                )
            )

    # Quiz Questions (migrated from static ASSESSMENT_BANK into DB)
    domain_skill_defaults = {
        "Python & FastAPI": "FastAPI",
        "Machine Learning & NLP": "Machine Learning",
        "React & Frontend": "React",
        "Databases & Data Structures": "PostgreSQL",
    }
    existing_q_keys = {row.question_key for row in db.query(QuizQuestion.question_key).all()}
    for domain_name, q_list in ASSESSMENT_BANK.items():
        for q in q_list:
            if q["id"] not in existing_q_keys:
                db.add(
                    QuizQuestion(
                        question_key=q["id"],
                        domain=domain_name,
                        topic=q["topic"],
                        subtopic=q.get("subtopic", ""),
                        difficulty=q.get("difficulty", "Medium"),
                        xp=q.get("xp", 25),
                        question=q["question"],
                        options_json=json.dumps(q["options"]),
                        correct_index=q["correct_index"],
                        explanation=q.get("explanation", ""),
                        skill_tag=domain_skill_defaults.get(domain_name, ""),
                        is_active=True,
                    )
                )

    # Default Platform Settings
    default_settings = [
        ("allow_student_registration", True, "Allow new students to self-register on the portal"),
        ("default_publish_resources", True, "Publish newly created learning resources by default"),
        ("require_import_confirmation", True, "Require explicit confirmation before overwriting existing datasets"),
        ("enable_ai_challenges", True, "Allow optional Ollama AI challenge generation when Ollama is online"),
    ]
    existing_settings = {row.key for row in db.query(PlatformSetting.key).all()}
    for k, val, desc in default_settings:
        if k not in existing_settings:
            db.add(
                PlatformSetting(
                    key=k,
                    value_json=json.dumps(val),
                    description=desc,
                    updated_by="system",
                )
            )

    db.commit()


def seed_demo_student(db: Session) -> Student:
    """Ensure demo student exists and has normalized Central Skill Profile + RoadmapTopic rows."""
    demo = db.query(Student).filter(Student.email == "archit@biet.edu").first()
    if not demo:
        demo = Student(
            full_name="Archit Nadiger",
            usn="4BD20IS029",
            email="archit@biet.edu",
            hashed_password=hash_password("edubridge123"),
            college="Bapuji Institute of Engineering and Technology, Davangere",
            branch="Information Science and Engineering",
            degree="B.E.",
            semester=6,
            graduation_year=2027,
            career_goal="Full Stack AI Engineer",
            skills_json=json.dumps(["Python", "FastAPI", "React", "JavaScript", "PostgreSQL", "Git"]),
            interests_json=json.dumps(["Machine Learning", "NLP", "Smart Education", "Hackathons"]),
            preferred_languages_json=json.dumps(["Python", "JavaScript", "SQL"]),
            target_roles_json=json.dumps(["Full Stack AI Engineer", "AI/ML Engineer"]),
            learning_goals="Master applied NLP, production FastAPI services, and Scikit-learn recommendation systems.",
            proficiency_levels_json=json.dumps({"Python": "Intermediate", "FastAPI": "Intermediate", "React": "Intermediate"}),
            knowledge_gaps_json=json.dumps(["spaCy NER", "Query Optimization"]),
            onboarding_completed=True,
            xp_points=240,
            level=1,
            current_streak=1,
            longest_streak=1,
            readiness_score=64.5,
        )
        db.add(demo)
        db.commit()
        db.refresh(demo)

    bootstrap_skills_from_profile(db, demo)

    roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.student_id == demo.id)
        .first()
    )
    if not roadmap:
        steps = [
            {
                "week": 1,
                "sequence_order": 1,
                "subject": "Backend & APIs",
                "topic": "FastAPI & PostgreSQL Architecture",
                "subtopics": ["Dependency Injection", "SQLAlchemy Sessions", "Pydantic Schemas"],
                "difficulty": "Intermediate",
                "prerequisites": ["Python Basics", "SQL Joins"],
                "learning_objectives": ["Design modular REST endpoints", "Prevent N+1 queries"],
                "description": "Design modular REST APIs with SQLAlchemy ORM and Pydantic validation.",
                "resources": ["FastAPI Official Tutorial", "SQLAlchemy 2.0 Patterns"],
                "estimated_hours": 5.0,
                "status": "completed",
                "is_remedial": False,
                "priority_score": 85.0,
                "milestone": "Build authenticated CRUD service",
            },
            {
                "week": 2,
                "sequence_order": 2,
                "subject": "AI/ML & NLP",
                "topic": "NLP & Resume Parsing with PyMuPDF + spaCy",
                "subtopics": ["PDF Stream Extraction", "PhraseMatcher", "Entity Validation"],
                "difficulty": "Intermediate",
                "prerequisites": ["Python Strings", "Regex"],
                "learning_objectives": ["Extract structured skills safely", "Handle scanned PDFs gracefully"],
                "description": "Extract structured entities and technical skills from PDF documents.",
                "resources": ["PyMuPDF Text Extraction Guide", "spaCy PhraseMatcher Lab"],
                "estimated_hours": 6.0,
                "status": "in_progress",
                "is_remedial": False,
                "priority_score": 80.0,
                "milestone": "Achieve 90%+ skill extraction precision",
            },
            {
                "week": 3,
                "sequence_order": 3,
                "subject": "Machine Learning",
                "topic": "Scikit-learn Recommendation Pipelines",
                "subtopics": ["TF-IDF Vectorization", "Cosine Similarity", "Explainable Scoring"],
                "difficulty": "Intermediate",
                "prerequisites": ["NumPy & Pandas", "Linear Algebra Basics"],
                "learning_objectives": ["Rank internships explainably", "Avoid data leakage"],
                "description": "Vectorize profiles and job descriptions using TF-IDF and cosine similarity.",
                "resources": ["Scikit-learn TfidfVectorizer Docs", "Cosine Similarity Walkthrough"],
                "estimated_hours": 5.0,
                "status": "pending",
                "is_remedial": False,
                "priority_score": 75.0,
                "milestone": "Rank top 5 internships dynamically",
            },
            {
                "week": 4,
                "sequence_order": 4,
                "subject": "Full Stack & GenAI",
                "topic": "React Dashboard & Ollama LLM Integration",
                "subtopics": ["Protected Routes", "SVG Analytics", "Ollama Fallback Patterns"],
                "difficulty": "Advanced",
                "prerequisites": ["React State & Hooks", "FastAPI Async I/O"],
                "learning_objectives": ["Connect local LLMs safely", "Render interactive analytics"],
                "description": "Connect local open-source LLMs via Ollama to a responsive React UI.",
                "resources": ["Ollama REST API Reference", "React Hooks Best Practices"],
                "estimated_hours": 6.0,
                "status": "pending",
                "is_remedial": False,
                "priority_score": 70.0,
                "milestone": "Deploy end-to-end EduBridge capstone",
            },
        ]
        roadmap = LearningRoadmap(
            student_id=demo.id,
            title="Full Stack AI Engineer — Personalized Roadmap",
            subject="Full Stack AI Engineer",
            target_role="Full Stack AI Engineer",
            is_remedial=False,
            total_topics=len(steps),
            completed_topics=1,
            adaptation_reason="Initial roadmap seeded for B.E. Information Science (Sem 6).",
            steps_json=json.dumps(steps),
            generated_by="EduBridge Adaptive Engine",
        )
        db.add(roadmap)
        db.flush()
        for s in steps:
            db.add(
                RoadmapTopic(
                    roadmap_id=roadmap.id,
                    student_id=demo.id,
                    sequence_order=s["sequence_order"],
                    subject=s["subject"],
                    topic=s["topic"],
                    subtopics_json=json.dumps(s["subtopics"]),
                    difficulty=s["difficulty"],
                    prerequisites_json=json.dumps(s["prerequisites"]),
                    learning_objectives_json=json.dumps(s["learning_objectives"]),
                    resources_json=json.dumps(s["resources"]),
                    estimated_hours=s["estimated_hours"],
                    status=s["status"],
                    is_remedial=s["is_remedial"],
                    priority_score=s["priority_score"],
                    milestone=s["milestone"],
                )
            )
    else:
        # Backfill RoadmapTopic rows if a legacy roadmap existed before v2 migration
        existing_topics = db.query(RoadmapTopic).filter(RoadmapTopic.roadmap_id == roadmap.id).count()
        if existing_topics == 0:
            raw_steps = json.loads(roadmap.steps_json or "[]")
            for idx, s in enumerate(raw_steps):
                status_val = "completed" if s.get("status") == "done" else s.get("status", "pending")
                db.add(
                    RoadmapTopic(
                        roadmap_id=roadmap.id,
                        student_id=demo.id,
                        sequence_order=s.get("week", idx + 1),
                        subject=roadmap.target_role,
                        topic=s.get("topic", f"Topic {idx + 1}"),
                        subtopics_json=json.dumps(s.get("subtopics", [])),
                        difficulty=s.get("difficulty", "Intermediate"),
                        prerequisites_json=json.dumps(s.get("prerequisites", [])),
                        learning_objectives_json=json.dumps(s.get("learning_objectives", [])),
                        resources_json=json.dumps(s.get("resources", [])),
                        estimated_hours=float(s.get("estimated_hours", 4.0)),
                        status=status_val,
                        is_remedial=roadmap.is_remedial,
                        milestone=s.get("milestone", ""),
                    )
                )

    db.commit()
    db.refresh(demo)
    return demo
