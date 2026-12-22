"""Resume processing (PyMuPDF), validation, secure storage, and NLP skill extraction."""
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple
import fitz  # PyMuPDF

from ..config import settings
from ..data.catalog import ROLE_CATALOG, ROLE_SKILL_MAP, SKILL_CATEGORIES, SKILL_TAXONOMY
from .skill_normalizer import canonicalize, find_skills

try:
    import spacy
    from spacy.matcher import PhraseMatcher

    _NLP = spacy.blank("en")
    _MATCHER = PhraseMatcher(_NLP.vocab, attr="LOWER")
    _MATCHER.add("SKILLS", [_NLP.make_doc(s) for s in SKILL_TAXONOMY])
except Exception:
    _NLP = None
    _MATCHER = None


def validate_pdf_upload(filename: str, raw_bytes: bytes) -> None:
    """Validate uploaded PDF size, extension, and PDF magic header."""
    if not filename or not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF resumes (.pdf) are supported.")
    if not raw_bytes:
        raise ValueError("Uploaded file is empty.")
    if len(raw_bytes) > settings.MAX_RESUME_SIZE_BYTES:
        mb = settings.MAX_RESUME_SIZE_BYTES // (1024 * 1024)
        raise ValueError(f"Resume file exceeds maximum allowed size of {mb} MB.")
    if not raw_bytes.lstrip().startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file header. Please upload a valid PDF document.")


def save_resume_privately(student_id: int, filename: str, raw_bytes: bytes) -> Path:
    """Store resume in an isolated student-specific directory outside web root."""
    safe_name = re.sub(r"[^a-zA-Z0-9._-]", "_", Path(filename).name)[:100] or "resume.pdf"
    target_dir = settings.UPLOAD_DIR / str(student_id)
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / safe_name
    target_path.write_bytes(raw_bytes)
    return target_path


def extract_text_from_pdf(file_bytes: bytes) -> Tuple[str, int]:
    """Extract plain text from a PDF byte stream using PyMuPDF; return (text, page_count)."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    if doc.needs_pass:
        doc.close()
        raise ValueError("Uploaded PDF is password-protected/encrypted and cannot be read.")
    pages_text = []
    page_count = len(doc)
    for page in doc:
        pages_text.append(page.get_text("text"))
    doc.close()
    return "\n".join(pages_text).strip(), page_count


def extract_skills_nlp(text: str) -> List[str]:
    """Canonical skills found in the resume. Uses the shared normalizer so 'ReactJS', 'Postgres', 'ML' and
    'REST APIs' resolve to the same names the job board and role catalog use."""
    return sorted(find_skills(text or ""))


_HEADINGS = {
    "education": r"education|academic|qualification",
    "skills": r"(?:technical )?skills|technologies|tech stack|tools",
    "projects": r"projects?|academic projects|personal projects",
    "experience": r"experience|internships?|work history|employment|training",
    "certifications": r"certifications?|courses|licenses|achievements|awards|honou?rs",
    "summary": r"summary|objective|profile|about me",
}


def _split_sections(text: str) -> Dict[str, List[str]]:
    """Group lines under the heading they follow (a heading is a short line that is just a section name)."""
    buckets: Dict[str, List[str]] = {k: [] for k in _HEADINGS}
    current = None
    for raw in text.splitlines():
        ln = raw.strip()
        if not ln:
            continue
        stripped = re.sub(r"[^A-Za-z& ]", "", ln).strip()
        matched = None
        if len(stripped) <= 32:
            for key, pat in _HEADINGS.items():
                if re.fullmatch(pat, stripped, flags=re.I):
                    matched = key
                    break
        if matched:
            current = matched
        elif current:
            buckets[current].append(ln)
    return buckets


def extract_resume_sections(text: str, extracted_skills: List[str]) -> Dict[str, Any]:
    """Structured sections (by real headings, with keyword fallback) plus per-skill evidence snippets."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    buckets = _split_sections(text)

    def kw(keys, n):
        return [ln for ln in lines if any(k in ln.lower() for k in keys)][:n]

    education = buckets["education"][:6] or kw(("b.e", "b.tech", "bachelor", "university", "vtu", "college", "cgpa", "gpa"), 5)
    projects = buckets["projects"][:8] or kw(("project", "built", "developed", "implemented", "platform"), 6)
    experience = buckets["experience"][:8] or kw(("intern", "internship", "experience", "worked", "trainee"), 5)
    certs = buckets["certifications"][:8] or kw(("certif", "coursera", "nptel", "udemy", "aws certified"), 5)

    skill_details = []
    for skill in extracted_skills:
        pat = re.compile(r"(?<![A-Za-z0-9+#.])" + re.escape(skill) + r"(?![A-Za-z0-9+#])", 0 if skill in ("C",) else re.I)
        snippet = ""
        for ln in lines:
            if pat.search(ln) and len(ln.split()) >= 4:  # prefer a real sentence over a bare skills list
                snippet = ln[:180]
                break
        if not snippet:
            snippet = next((ln[:180] for ln in lines if pat.search(ln)), "")
        skill_details.append(
            {
                "skill_name": skill,
                "category": SKILL_CATEGORIES.get(skill, "Technical"),
                "context_snippet": snippet or f"Matched '{skill}' in resume document",
                "evidenced": bool(snippet and len(snippet.split()) >= 6),
            }
        )

    return {
        "nlp_engine": "spaCy PhraseMatcher + Taxonomy" if _NLP is not None else "Token Boundary NLP + Taxonomy",
        "education": education,
        "projects": projects,
        "experience": experience,
        "certifications": certs,
        "has_summary": bool(buckets["summary"]),
        "skill_details": skill_details,
    }


_ACTION_VERBS = (
    "built", "developed", "designed", "implemented", "created", "led", "optimized", "optimised", "deployed", "automated",
    "reduced", "improved", "engineered", "integrated", "analyzed", "analysed", "architected", "launched", "trained",
    "migrated", "secured", "tested", "managed", "won", "published",
)


def ats_breakdown(text: str, extracted_skills: List[str]) -> Dict[str, Any]:
    """Transparent ATS-style score (0-100) split into components, each with the tip shown when it is weak."""
    lower = text.lower()
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    buckets = _split_sections(text)
    comp: Dict[str, Dict[str, Any]] = {}

    def add(key, label, pts, max_pts, tip):
        comp[key] = {"label": label, "points": round(pts, 1), "max": max_pts, "tip": "" if pts >= max_pts * 0.8 else tip}

    add("skills", "Relevant skills found", min(len(extracted_skills) * 2.5, 25), 25,
        "Add specific technologies (frameworks, databases, cloud, security tools) used in your projects.")

    sentence_lines = [ln for ln in lines if len(ln.split()) >= 6]
    evidenced = 0
    for sk in extracted_skills:
        pat = re.compile(r"(?<![A-Za-z0-9+#.])" + re.escape(sk) + r"(?![A-Za-z0-9+#])", re.I)
        if any(pat.search(ln) for ln in sentence_lines):
            evidenced += 1
    ratio = evidenced / len(extracted_skills) if extracted_skills else 0.0
    add("evidence", "Skills backed by project/experience lines", ratio * 15, 15,
        "Many skills appear only in a list. Mention each key skill inside a project or internship bullet.")

    contact = 0.0
    contact += 5 if re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", text) else 0
    contact += 4 if re.search(r"(?<!\d)(?:\+?91[- ]?)?[6-9]\d{9}(?!\d)", text) else 0
    contact += 3 if "linkedin" in lower else 0
    contact += 3 if "github" in lower else 0
    add("contact", "Contact details and profile links", contact, 15, "Add email, phone, LinkedIn and GitHub links at the top.")

    sec = sum(5 for k in ("education", "skills", "projects", "experience") if buckets[k] or k in lower)
    add("sections", "Standard sections present", min(sec, 20), 20, "Use clear headings: Education, Skills, Projects, Experience/Internships.")

    metrics = sum(1 for ln in lines if re.search(r"\d+\s*(%|x\b|k\b|\+|users|ms|seconds|hours|requests)", ln, re.I))
    add("impact", "Measurable results", min(metrics * 5, 15), 15, "Quantify outcomes, e.g. 'cut API latency by 40%' or 'served 500+ users'.")

    verbs = sum(1 for ln in lines if ln.lower().lstrip("-•* ").split(" ")[0].rstrip(",.:") in _ACTION_VERBS)
    add("verbs", "Action-verb bullets", min(verbs * 2.5, 10), 10, "Start bullets with action verbs: Built, Designed, Deployed, Automated.")

    total = round(min(sum(c["points"] for c in comp.values()), 100.0), 1)
    notes: List[str] = []
    if len(text) < 1200:
        notes.append("Resume text is very short; aim for one dense page with projects and results.")
    if len(extracted_skills) >= 12 and ratio < 0.4:
        notes.append("Looks keyword-heavy: recruiters distrust long skill lists without proof in projects.")
    return {"total": total, "components": comp, "notes": notes}


def compute_ats_score(text: str, extracted_skills: List[str]) -> Tuple[float, List[str]]:
    """Return (score, feedback). Feedback lists every weak component's tip plus overall notes."""
    bd = ats_breakdown(text, extracted_skills)
    feedback = [c["tip"] for c in bd["components"].values() if c["tip"]] + bd["notes"]
    return bd["total"], feedback


def rank_roles_for_skills(have_skills: List[str], top_n: int = 5) -> List[Dict[str, Any]]:
    """Which roles in the whole catalog does this skill set already fit? (required counts 75%, preferred 25%)."""
    have = {s.lower() for s in have_skills}
    scored = []
    for name, spec in ROLE_SKILL_MAP.items():
        req, pref = spec["required"], spec.get("preferred", [])
        if not req:
            continue
        got_req = [x for x in req if x.lower() in have]
        got_pref = [x for x in pref if x.lower() in have]
        pct = 100 * (0.75 * len(got_req) / len(req) + (0.25 * len(got_pref) / len(pref) if pref else 0.25 * len(got_req) / len(req)))
        scored.append(
            {
                "role": name,
                "category": (ROLE_CATALOG.get(name) or {}).get("category", "Other"),
                "fit_percent": round(pct),
                "matched": got_req,
                "missing": [x for x in req if x.lower() not in have][:4],
            }
        )
    scored.sort(key=lambda r: r["fit_percent"], reverse=True)
    return [r for r in scored if len(r["matched"]) >= 2][:top_n]


def analyze_resume_skill_gaps(
    extracted_skills: List[str],
    profile_skills: List[str],
    career_goal: str,
) -> Dict[str, Any]:
    """Compare resume skills against the target role, the whole role catalog, and give concrete next actions."""
    role_spec = ROLE_SKILL_MAP.get(career_goal, ROLE_SKILL_MAP["Full Stack AI Engineer"])
    extracted_lower = {s.lower() for s in extracted_skills}
    profile_lower = {s.lower() for s in profile_skills}
    combined = extracted_lower | profile_lower

    required = role_spec["required"]
    preferred = role_spec.get("preferred", [])
    already_present = [s for s in required if s.lower() in combined]
    missing_skills = [s for s in required if s.lower() not in combined]
    missing_preferred = [s for s in preferred if s.lower() not in combined]
    newly_discovered = [s for s in extracted_skills if s.lower() not in profile_lower]
    on_resume = [s for s in required if s.lower() in extracted_lower]
    only_in_profile = [s for s in required if s.lower() in profile_lower and s.lower() not in extracted_lower]

    fit = round(100 * len(already_present) / len(required)) if required else 0
    best_roles = rank_roles_for_skills(sorted(combined and (set(extracted_skills) | set(profile_skills))))
    next_actions = [
        {
            "skill": sk,
            "learn": f"/resources?skill={sk}",
            "practice": "/projects",
            "verify": "/games",
        }
        for sk in missing_skills[:5]
    ]
    return {
        "target_role": career_goal,
        "role_fit_percent": fit,
        "already_present": already_present,
        "on_resume": on_resume,
        "in_profile_not_on_resume": only_in_profile,
        "newly_discovered": newly_discovered,
        "missing_required_skills": missing_skills,
        "missing_preferred_skills": missing_preferred,
        "best_fit_roles": best_roles,
        "next_actions": next_actions,
        "needs_assessment_verification": extracted_skills,
        "note": "Resume extraction identifies claimed skills; complete interactive game assessments to verify proficiency.",
    }


def latest_resume_context(db, student) -> Dict[str, Any] | None:
    """Skills + best-fit roles from the student's most recent resume (confirmed first, rejected excluded).
    Used by the Job Board 'Find jobs from my resume' flow."""
    from ..models import ExtractedResumeSkill, ResumeRecord
    import json as _json

    rec = db.query(ResumeRecord).filter(ResumeRecord.student_id == student.id).order_by(ResumeRecord.created_at.desc()).first()
    if rec is None:
        return None
    rows = db.query(ExtractedResumeSkill).filter(ExtractedResumeSkill.resume_id == rec.id).all()
    rejected = {r.skill_name.lower() for r in rows if r.status == "rejected"}
    try:
        extracted = _json.loads(rec.extracted_skills_json or "[]")
    except ValueError:
        extracted = []
    confirmed = [r.skill_name for r in rows if r.status == "confirmed"]
    skills = [s for s in dict.fromkeys(confirmed + extracted) if s.lower() not in rejected]
    return {
        "resume_id": rec.id,
        "filename": rec.filename,
        "skills": skills,
        "best_fit_roles": rank_roles_for_skills(skills),
    }
