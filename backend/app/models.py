"""Normalized SQLAlchemy ORM models representing EduBridge AI entities."""
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from .database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    usn = Column(String(40), unique=True, index=True, nullable=True)
    email = Column(String(160), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    college = Column(String(180), default="Bapuji Institute of Engineering and Technology, Davangere")
    branch = Column(String(120), default="Information Science and Engineering")
    degree = Column(String(80), default="B.E.")
    semester = Column(Integer, default=6)
    graduation_year = Column(Integer, default=2027)
    career_goal = Column(String(160), default="Full Stack AI Engineer")
    skills_json = Column(Text, default="[]")
    interests_json = Column(Text, default="[]")
    preferred_languages_json = Column(Text, default="[]")
    target_roles_json = Column(Text, default="[]")
    learning_goals = Column(Text, default="")
    proficiency_levels_json = Column(Text, default="{}")
    knowledge_gaps_json = Column(Text, default="[]")
    onboarding_completed = Column(Boolean, default=False)
    xp_points = Column(Integer, default=120)
    level = Column(Integer, default=1)
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    last_activity_date = Column(String(20), nullable=True)
    readiness_score = Column(Float, default=45.0)
    is_active = Column(Boolean, default=True)
    deactivated_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    assessments = relationship("AssessmentAttempt", back_populates="student", cascade="all, delete-orphan")
    roadmaps = relationship("LearningRoadmap", back_populates="student", cascade="all, delete-orphan")
    resumes = relationship("ResumeRecord", back_populates="student", cascade="all, delete-orphan")
    central_skills = relationship("StudentSkill", back_populates="student", cascade="all, delete-orphan")
    skill_evidence = relationship("SkillEvidence", back_populates="student", cascade="all, delete-orphan")
    topic_performances = relationship("TopicPerformance", back_populates="student", cascade="all, delete-orphan")
    gap_reports = relationship("KnowledgeGapReport", back_populates="student", cascade="all, delete-orphan")
    project_progress = relationship("StudentProject", back_populates="student", cascade="all, delete-orphan")
    saved_opportunities = relationship("SavedOpportunity", back_populates="student", cascade="all, delete-orphan")
    resource_progress = relationship("StudentResourceProgress", back_populates="student", cascade="all, delete-orphan")
    achievements = relationship("StudentAchievement", back_populates="student", cascade="all, delete-orphan")
    xp_transactions = relationship("XPTransaction", back_populates="student", cascade="all, delete-orphan")
    streaks = relationship("LearningStreak", back_populates="student", cascade="all, delete-orphan")
    activities = relationship("StudentActivity", back_populates="student", cascade="all, delete-orphan")


class StudentSkill(Base):
    """Central Student Skill Profile record per student + skill."""
    __tablename__ = "student_skills"
    __table_args__ = (UniqueConstraint("student_id", "skill_name", name="uq_student_skill_name"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(100), nullable=False, index=True)
    category = Column(String(80), default="General")
    source_summary = Column(String(140), default="self_reported")
    self_reported_level = Column(String(40), nullable=True)
    assessment_level = Column(String(40), nullable=True)
    combined_proficiency = Column(String(40), default="Self-Reported")
    confidence_score = Column(Float, default=30.0)
    is_verified = Column(Boolean, default=False)
    is_self_reported = Column(Boolean, default=False)
    is_resume_extracted = Column(Boolean, default=False)
    is_project_demonstrated = Column(Boolean, default=False)
    learning_progress = Column(Float, default=0.0)
    weaknesses_json = Column(Text, default="[]")
    related_topics_json = Column(Text, default="[]")
    last_assessed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    student = relationship("Student", back_populates="central_skills")
    evidence_items = relationship("SkillEvidence", back_populates="student_skill", cascade="all, delete-orphan")


class SkillEvidence(Base):
    """Audit trail of every signal contributing to a StudentSkill."""
    __tablename__ = "skill_evidence"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    student_skill_id = Column(Integer, ForeignKey("student_skills.id", ondelete="CASCADE"), nullable=False, index=True)
    source_type = Column(String(40), nullable=False)  # self_reported | resume_extracted | assessment | project | roadmap
    source_ref = Column(String(160), default="")
    evidence_detail = Column(Text, default="")
    proficiency_signal = Column(Float, default=30.0)
    verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="skill_evidence")
    student_skill = relationship("StudentSkill", back_populates="evidence_items")


class AssessmentAttempt(Base):
    """Shared game-based assessment attempt log across all 6 game modes."""
    __tablename__ = "assessment_attempts"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    domain = Column(String(100), nullable=False)
    game_type = Column(String(50), default="knowledge_quest")
    topic = Column(String(120), default="")
    subtopic = Column(String(120), default="")
    difficulty = Column(String(40), default="Mixed")
    score = Column(Float, nullable=False)
    total_questions = Column(Integer, nullable=False)
    correct_answers = Column(Integer, nullable=False)
    incorrect_answers = Column(Integer, default=0)
    accuracy = Column(Float, default=0.0)
    time_taken_seconds = Column(Integer, default=0)
    hints_used = Column(Integer, default=0)
    xp_earned = Column(Integer, default=0)
    completion_status = Column(String(30), default="completed")
    weak_topics_json = Column(Text, default="[]")
    breakdown_json = Column(Text, default="[]")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="assessments")
    responses = relationship("AttemptResponse", back_populates="attempt", cascade="all, delete-orphan")


class AttemptResponse(Base):
    """Per-challenge answer record inside an assessment attempt."""
    __tablename__ = "attempt_responses"

    id = Column(Integer, primary_key=True, index=True)
    attempt_id = Column(Integer, ForeignKey("assessment_attempts.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    challenge_key = Column(String(80), nullable=False)
    topic = Column(String(120), nullable=False)
    subtopic = Column(String(120), default="")
    difficulty = Column(String(30), default="Medium")
    is_correct = Column(Boolean, nullable=False)
    time_spent_seconds = Column(Integer, default=0)
    hint_used = Column(Boolean, default=False)
    submitted_answer_json = Column(Text, default="{}")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    attempt = relationship("AssessmentAttempt", back_populates="responses")


class GameChallenge(Base):
    """Structured challenge bank across all 6 interactive game modes."""
    __tablename__ = "game_challenges"

    id = Column(Integer, primary_key=True, index=True)
    challenge_key = Column(String(80), unique=True, index=True, nullable=False)
    game_type = Column(String(50), nullable=False, index=True)
    subject = Column(String(100), nullable=False, index=True)
    topic = Column(String(120), nullable=False, index=True)
    subtopic = Column(String(120), default="")
    difficulty = Column(String(30), default="Medium")
    learning_objective = Column(String(255), default="")
    xp_reward = Column(Integer, default=30)
    level_number = Column(Integer, default=1)
    payload_json = Column(Text, nullable=False)
    solution_json = Column(Text, nullable=False)
    explanation = Column(Text, default="")
    hint = Column(Text, default="")
    generated_by = Column(String(60), default="Curated Bank")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class LearningRoadmap(Base):
    __tablename__ = "learning_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    subject = Column(String(120), default="Career Track")
    target_role = Column(String(120), nullable=False)
    is_remedial = Column(Boolean, default=False)
    total_topics = Column(Integer, default=0)
    completed_topics = Column(Integer, default=0)
    adaptation_reason = Column(Text, default="")
    steps_json = Column(Text, default="[]")
    generated_by = Column(String(60), default="EduBridge Adaptive Engine")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="roadmaps")
    topics = relationship("RoadmapTopic", back_populates="roadmap", cascade="all, delete-orphan")


class RoadmapTopic(Base):
    __tablename__ = "roadmap_topics"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("learning_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    sequence_order = Column(Integer, nullable=False)
    subject = Column(String(120), default="Core Computing")
    topic = Column(String(180), nullable=False)
    subtopics_json = Column(Text, default="[]")
    difficulty = Column(String(40), default="Intermediate")
    prerequisites_json = Column(Text, default="[]")
    learning_objectives_json = Column(Text, default="[]")
    resources_json = Column(Text, default="[]")
    estimated_hours = Column(Float, default=3.0)
    status = Column(String(30), default="pending")  # pending | in_progress | completed
    is_remedial = Column(Boolean, default=False)
    priority_score = Column(Float, default=50.0)
    milestone = Column(String(255), default="")
    completed_at = Column(DateTime(timezone=True), nullable=True)

    roadmap = relationship("LearningRoadmap", back_populates="topics")


class ResumeRecord(Base):
    __tablename__ = "resume_records"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    stored_path = Column(String(300), default="")
    file_size_bytes = Column(Integer, default=0)
    processing_status = Column(String(40), default="needs_review")
    extracted_text = Column(Text, nullable=False)
    extracted_skills_json = Column(Text, default="[]")
    parsed_sections_json = Column(Text, default="{}")
    ats_feedback_json = Column(Text, default="[]")
    ats_score = Column(Float, default=0.0)
    error_detail = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="resumes")
    extracted_skill_rows = relationship("ExtractedResumeSkill", back_populates="resume", cascade="all, delete-orphan")


class ExtractedResumeSkill(Base):
    __tablename__ = "extracted_resume_skills"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resume_records.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_name = Column(String(100), nullable=False)
    category = Column(String(80), default="Technical")
    context_snippet = Column(String(255), default="")
    status = Column(String(30), default="pending_review")  # pending_review | confirmed | rejected
    created_at = Column(DateTime(timezone=True), default=utcnow)

    resume = relationship("ResumeRecord", back_populates="extracted_skill_rows")


class TopicPerformance(Base):
    __tablename__ = "topic_performance"
    __table_args__ = (UniqueConstraint("student_id", "topic", name="uq_student_topic_perf"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    subject = Column(String(100), default="General")
    topic = Column(String(120), nullable=False, index=True)
    subtopic = Column(String(120), default="")
    attempts_count = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    total_count = Column(Integer, default=0)
    accuracy = Column(Float, default=0.0)
    avg_time_seconds = Column(Float, default=0.0)
    total_hints_used = Column(Integer, default=0)
    trend = Column(String(30), default="Stable")
    classification = Column(String(40), default="Not Yet Assessed")
    classification_reason = Column(Text, default="")
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    student = relationship("Student", back_populates="topic_performances")


class KnowledgeGapReport(Base):
    __tablename__ = "knowledge_gap_reports"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    overall_level = Column(String(40), default="Beginner")
    strong_topics_json = Column(Text, default="[]")
    weak_topics_json = Column(Text, default="[]")
    missing_prerequisites_json = Column(Text, default="[]")
    revision_topics_json = Column(Text, default="[]")
    ready_for_advanced_json = Column(Text, default="[]")
    analysis_method = Column(String(80), default="Hybrid Rule-Based")
    explanation_summary = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="gap_reports")


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    topic = Column(String(120), nullable=False, index=True)
    subject = Column(String(100), default="General")
    resource_type = Column(String(40), default="Documentation")
    description = Column(Text, default="")
    difficulty = Column(String(40), default="Beginner")
    source = Column(String(100), default="Official Docs")
    url = Column(String(300), nullable=False)
    cost = Column(String(40), default="Free")
    skills_json = Column(Text, default="[]")
    is_published = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class StudentResourceProgress(Base):
    __tablename__ = "student_resource_progress"
    __table_args__ = (UniqueConstraint("student_id", "resource_id", name="uq_student_resource"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    resource_id = Column(Integer, ForeignKey("learning_resources.id", ondelete="CASCADE"), nullable=False, index=True)
    is_saved = Column(Boolean, default=False)
    is_completed = Column(Boolean, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="resource_progress")


class InternshipListing(Base):
    __tablename__ = "internship_listings"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(160), nullable=False)
    company = Column(String(140), nullable=False)
    description = Column(Text, nullable=False)
    required_skills_json = Column(Text, default="[]")
    preferred_skills_json = Column(Text, default="[]")
    eligibility = Column(String(180), default="B.E./B.Tech CSE/ISE/AI students")
    location = Column(String(120), default="Bengaluru / Remote")
    work_mode = Column(String(60), default="Hybrid")
    duration = Column(String(60), default="6 Months")
    stipend = Column(String(80), default="Not Disclosed")
    deadline = Column(String(40), default="Rolling / Demo Listing")
    apply_url = Column(String(300), default="")
    category = Column(String(80), default="Software & AI")
    is_demo = Column(Boolean, default=True)
    is_published = Column(Boolean, default=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ProjectListing(Base):
    __tablename__ = "project_listings"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(180), nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(String(40), default="Intermediate")
    domain = Column(String(100), default="Full Stack")
    tech_stack_json = Column(Text, default="[]")
    required_skills_json = Column(Text, default="[]")
    learning_objectives_json = Column(Text, default="[]")
    expected_outcome = Column(Text, default="")
    implementation_steps_json = Column(Text, default="[]")
    resources_json = Column(Text, default="[]")
    portfolio_value = Column(String(160), default="High placement portfolio impact")
    duration = Column(String(60), default="2 Weeks")


class StudentProject(Base):
    __tablename__ = "student_projects"
    __table_args__ = (UniqueConstraint("student_id", "project_id", name="uq_student_project"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("project_listings.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(30), default="saved")  # saved | in_progress | completed
    progress_percent = Column(Integer, default=0)
    github_url = Column(String(300), default="")
    notes = Column(Text, default="")
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    student = relationship("Student", back_populates="project_progress")


class EventListing(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    organizer = Column(String(160), nullable=False)
    description = Column(Text, nullable=False)
    event_date = Column(String(40), nullable=False)
    registration_deadline = Column(String(40), default="Check organizer portal")
    location = Column(String(120), default="Online")
    venue = Column(String(200), default="")
    city = Column(String(80), default="")
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    end_date = Column(String(40), default="")
    source_note = Column(String(200), default="")
    mode = Column(String(60), default="Online")
    eligibility = Column(String(160), default="Open to engineering students")
    registration_url = Column(String(300), default="")
    category = Column(String(60), default="Hackathon")
    tags_json = Column(Text, default="[]")
    prize = Column(String(120), default="Certificates & Recognition")
    is_demo = Column(Boolean, default=True)
    is_published = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class JobListing(Base):
    """Real job posting pulled from an external provider (Adzuna, Remotive, ...)."""
    __tablename__ = "job_listings"
    __table_args__ = (UniqueConstraint("source", "external_id", name="uq_job_source_external"),)

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    source = Column(String(40), nullable=False, index=True)
    external_id = Column(String(120), nullable=False)
    title = Column(String(220), nullable=False)
    company = Column(String(180), default="Company not disclosed")
    company_logo_url = Column(String(500), default="")
    location = Column(String(180), default="")
    work_mode = Column(String(40), default="On-site")  # Remote | Hybrid | On-site
    job_type = Column(String(40), default="Full-time")
    experience_level = Column(String(40), default="Not specified")  # Internship | Fresher | Entry | Mid | Senior
    description = Column(Text, default="")
    requirements_json = Column(Text, default="[]")
    tech_skills_json = Column(Text, default="[]")
    salary_min = Column(Float, nullable=True)
    salary_max = Column(Float, nullable=True)
    salary_currency = Column(String(8), default="INR")
    salary_text = Column(String(160), default="")
    salary_is_predicted = Column(Boolean, default=False)
    apply_url = Column(String(800), default="")
    category = Column(String(120), default="")
    posted_at = Column(DateTime(timezone=True), nullable=True)
    fetched_at = Column(DateTime(timezone=True), default=utcnow)
    is_direct = Column(Boolean, default=False)  # True when apply_url is the employer's own hiring page
    is_active = Column(Boolean, default=True, index=True)


class JobSyncLog(Base):
    """One row per provider fetch; drives cache TTL and surfaces provider errors."""
    __tablename__ = "job_sync_logs"

    id = Column(Integer, primary_key=True, index=True)
    query_key = Column(String(200), nullable=False, index=True)
    source = Column(String(40), nullable=False)
    fetched_at = Column(DateTime(timezone=True), default=utcnow, index=True)
    result_count = Column(Integer, default=0)
    status = Column(String(20), default="ok")  # ok | error | skipped
    error = Column(Text, default="")


class SavedOpportunity(Base):
    __tablename__ = "saved_opportunities"
    __table_args__ = (UniqueConstraint("student_id", "opportunity_type", "item_slug", name="uq_saved_opp"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    opportunity_type = Column(String(30), nullable=False)  # internship | event
    item_slug = Column(String(100), nullable=False)
    status = Column(String(30), default="saved")  # saved | applied
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="saved_opportunities")


class Achievement(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(60), unique=True, nullable=False, index=True)
    title = Column(String(120), nullable=False)
    description = Column(String(255), nullable=False)
    icon = Column(String(40), default="award")
    xp_bonus = Column(Integer, default=50)
    category = Column(String(50), default="Assessment")
    criteria_text = Column(String(160), default="")


class StudentAchievement(Base):
    __tablename__ = "student_achievements"
    __table_args__ = (UniqueConstraint("student_id", "achievement_id", name="uq_student_ach"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    achievement_id = Column(Integer, ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False, index=True)
    unlocked_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="achievements")


class XPTransaction(Base):
    __tablename__ = "xp_transactions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = Column(Integer, nullable=False)
    source = Column(String(60), nullable=False)
    description = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="xp_transactions")


class LearningStreak(Base):
    __tablename__ = "learning_streaks"
    __table_args__ = (UniqueConstraint("student_id", "activity_date", name="uq_student_streak_date"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    activity_date = Column(String(20), nullable=False)
    activities_count = Column(Integer, default=1)
    xp_earned = Column(Integer, default=0)
    minutes_spent = Column(Integer, default=10)

    student = relationship("Student", back_populates="streaks")


class StudentActivity(Base):
    __tablename__ = "student_activity"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    activity_type = Column(String(60), nullable=False)
    title = Column(String(200), nullable=False)
    detail = Column(Text, default="")
    xp_delta = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    student = relationship("Student", back_populates="activities")


class AIRecommendationHistory(Base):
    __tablename__ = "ai_recommendation_history"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    module = Column(String(60), nullable=False)
    method = Column(String(60), default="Hybrid Engine")
    summary = Column(Text, default="")
    payload_json = Column(Text, default="{}")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class AdminUser(Base):
    """Dedicated Administrator account table strictly separated from Student accounts."""
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class QuizQuestion(Base):
    """Database-managed quiz and assessment questions (replaces static ASSESSMENT_BANK)."""
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    question_key = Column(String(80), unique=True, index=True, nullable=False)
    domain = Column(String(100), nullable=False, index=True)
    topic = Column(String(120), nullable=False, index=True)
    subtopic = Column(String(120), default="")
    difficulty = Column(String(30), default="Medium")
    xp = Column(Integer, default=25)
    question = Column(Text, nullable=False)
    options_json = Column(Text, nullable=False)
    correct_index = Column(Integer, nullable=False)
    explanation = Column(Text, default="")
    skill_tag = Column(String(80), default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class AdminAuditLog(Base):
    """Audit trail for privileged administrator operations (never logs secrets or passwords)."""
    __tablename__ = "admin_audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    admin_id = Column(Integer, ForeignKey("admins.id", ondelete="SET NULL"), nullable=True, index=True)
    admin_email = Column(String(160), nullable=False)
    action = Column(String(80), nullable=False, index=True)
    entity_type = Column(String(80), nullable=False, index=True)
    entity_id = Column(String(80), default="")
    summary = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class PlatformSetting(Base):
    """Key-value platform and dataset management configuration."""
    __tablename__ = "platform_settings"

    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(80), unique=True, index=True, nullable=False)
    value_json = Column(Text, default="{}")
    description = Column(String(255), default="")
    updated_by = Column(String(160), default="system")
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class DatasetHistory(Base):
    """Tracks dataset creations, edits, deletions, imports, and exports."""
    __tablename__ = "dataset_history"

    id = Column(Integer, primary_key=True, index=True)
    admin_email = Column(String(160), nullable=False)
    dataset_type = Column(String(60), nullable=False)  # game_challenge | quiz_question | learning_resource
    action = Column(String(40), nullable=False)  # create | update | delete | import | export
    record_count = Column(Integer, default=1)
    detail = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
