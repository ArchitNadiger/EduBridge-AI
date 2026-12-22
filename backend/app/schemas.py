"""Pydantic request and response schemas for EduBridge AI."""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field

from typing import Annotated  # noqa: E402
from pydantic import AfterValidator  # noqa: E402


def _known_role(value: str) -> str:
    import difflib

    from .data.catalog import ROLE_SKILL_MAP

    if value in ROLE_SKILL_MAP:
        return value
    lowered = {name.lower(): name for name in ROLE_SKILL_MAP}
    if value.strip().lower() in lowered:
        return lowered[value.strip().lower()]
    # Older clients sent free text ('Backend Engineer'): map to the closest catalog role instead of failing.
    close = difflib.get_close_matches(value, list(ROLE_SKILL_MAP), n=1, cutoff=0.6)
    if close:
        return close[0]
    raise ValueError("Unknown career role - pick one from the Target Career Role list.")


RoleName = Annotated[str, AfterValidator(_known_role)]



class StudentRegister(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6)
    usn: Optional[str] = None
    college: str = "Bapuji Institute of Engineering and Technology, Davangere"
    branch: str = "Information Science and Engineering"
    degree: str = "B.E."
    semester: int = Field(default=6, ge=1, le=8)
    graduation_year: int = Field(default=2027, ge=2020, le=2035)
    career_goal: RoleName = "Full Stack AI Engineer"
    skills: List[str] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)


class StudentLogin(BaseModel):
    email: EmailStr
    password: str


class StudentProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    usn: Optional[str] = None
    college: Optional[str] = None
    branch: Optional[str] = None
    degree: Optional[str] = None
    semester: Optional[int] = Field(default=None, ge=1, le=8)
    graduation_year: Optional[int] = Field(default=None, ge=2020, le=2035)
    career_goal: Optional[RoleName] = None
    skills: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    preferred_languages: Optional[List[str]] = None
    target_roles: Optional[List[str]] = None
    learning_goals: Optional[str] = None
    proficiency_levels: Optional[Dict[str, str]] = None
    onboarding_completed: Optional[bool] = None


class OnboardingPayload(BaseModel):
    college: str = "Bapuji Institute of Engineering and Technology, Davangere"
    branch: str = "Information Science and Engineering"
    degree: str = "B.E."
    semester: int = Field(default=6, ge=1, le=8)
    graduation_year: int = Field(default=2027, ge=2020, le=2035)
    career_goal: RoleName = "Full Stack AI Engineer"
    target_roles: List[str] = Field(default_factory=list)
    preferred_languages: List[str] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    interests: List[str] = Field(default_factory=list)
    learning_goals: str = ""
    proficiency_levels: Dict[str, str] = Field(default_factory=dict)


class SkillUpsertRequest(BaseModel):
    skill_name: str = Field(..., min_length=1, max_length=100)
    self_reported_level: str = "Beginner"


class StudentOut(BaseModel):
    id: int
    full_name: str
    usn: Optional[str]
    email: str
    college: str
    branch: str
    degree: str
    semester: int
    graduation_year: int
    career_goal: RoleName
    skills: List[str]
    interests: List[str]
    preferred_languages: List[str]
    target_roles: List[str]
    learning_goals: str
    proficiency_levels: Dict[str, str]
    knowledge_gaps: List[str]
    onboarding_completed: bool
    xp_points: int
    level: int
    current_streak: int
    longest_streak: int
    readiness_score: float


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    student: StudentOut


class RoadmapRequest(BaseModel):
    target_role: Optional[str] = None
    focus_gaps: List[str] = Field(default_factory=list)
    is_remedial: bool = False


class RoadmapTopicStatusUpdate(BaseModel):
    status: str  # pending | in_progress | completed


class AssessmentSubmission(BaseModel):
    domain: str
    answers: dict[str, int]


class GameChallengeResponseItem(BaseModel):
    challenge_key: str
    selected_index: Optional[int] = None
    pairs: Optional[Dict[str, str]] = None
    selected_line: Optional[int] = None
    fixed_code: Optional[str] = None
    answer: Optional[str] = None
    ordered_ids: Optional[List[str]] = None
    hint_used: bool = False
    time_spent_seconds: int = 0


class GameSessionSubmit(BaseModel):
    game_type: str
    responses: List[GameChallengeResponseItem]
    total_time_seconds: int = 0
    domain_label: Optional[str] = None


class GenerateChallengeRequest(BaseModel):
    subject: str = "Python Programming"
    topic: str = "Functions"
    difficulty: str = "Medium"


class ResumeTextFallbackRequest(BaseModel):
    filename: str = "pasted_resume.txt"
    text: str = Field(..., min_length=30)


class ResumeSkillReviewRequest(BaseModel):
    confirmed_skills: List[str] = Field(default_factory=list)
    rejected_skills: List[str] = Field(default_factory=list)
    custom_skills: List[str] = Field(default_factory=list)


class ResourceToggleRequest(BaseModel):
    is_saved: Optional[bool] = None
    is_completed: Optional[bool] = None


class OpportunitySaveRequest(BaseModel):
    opportunity_type: str  # internship | event | job
    item_slug: str
    status: str = "saved"  # saved | applied | interview | offer | rejected | remove


class ProjectProgressRequest(BaseModel):
    status: str = "in_progress"  # saved | in_progress | completed
    progress_percent: int = Field(default=0, ge=0, le=100)
    github_url: str = ""
    notes: str = ""


class GuidanceRequest(BaseModel):
    platform: str  # linkedin | github | portfolio | interview
    target_role: Optional[str] = None
    custom_notes: Optional[str] = None


class GenericMessage(BaseModel):
    message: str
    data: Optional[Any] = None
