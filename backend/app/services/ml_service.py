"""Machine Learning recommendation engine using Scikit-learn, NumPy, and Pandas."""
from typing import Dict, List, Any, Optional
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ..data.catalog import INTERNSHIPS, LEARNING_RESOURCES, PROJECTS, ROLE_SKILL_MAP, TECH_EVENTS


def _build_student_corpus(skills: List[str], interests: List[str], career_goal: str) -> str:
    parts = skills + interests + [career_goal]
    return " ".join([p for p in parts if p]).strip() or "Python Software Engineering"


def recommend_internships(
    skills: List[str],
    interests: List[str],
    career_goal: str,
    skill_proficiencies: Optional[Dict[str, Dict[str, Any]]] = None,
    listings: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Rank internships with explainable TF-IDF similarity + Central Skill Profile competency fit."""
    items = INTERNSHIPS if listings is None else listings
    if not items:
        return []
    df = pd.DataFrame(items)
    student_text = _build_student_corpus(skills, interests, career_goal)
    item_texts = [
        f"{row['title']} {row['description']} {' '.join(row['required_skills'])} {' '.join(row.get('preferred_skills', []))}"
        for _, row in df.iterrows()
    ]

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform([student_text] + item_texts)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    prof_map = {k.lower(): v for k, v in (skill_proficiencies or {}).items()}
    student_skill_set = {s.lower() for s in skills}
    results: List[Dict[str, Any]] = []

    for idx, row in df.iterrows():
        req = row["required_skills"]
        pref = row.get("preferred_skills", [])
        matched = []
        needs_improvement = []
        missing = []
        weighted_hits = 0.0

        for s in req:
            sl = s.lower()
            if sl in student_skill_set:
                matched.append(s)
                info = prof_map.get(sl, {})
                if info.get("is_verified"):
                    weighted_hits += 1.0
                else:
                    weighted_hits += 0.65
                    if info.get("assessment_level") in ("Beginner", "Developing") or not info.get("is_verified"):
                        needs_improvement.append(s)
            else:
                missing.append(s)

        overlap_ratio = weighted_hits / max(len(req), 1)
        pref_hits = [p for p in pref if p.lower() in student_skill_set]
        combined_score = float(np.round((0.60 * overlap_ratio + 0.32 * sims[idx] + 0.08 * (len(pref_hits) / max(len(pref), 1))) * 100, 1))
        match_score = min(max(combined_score, 8.0), 99.0)

        reasons = [
            f"Matches {len(matched)} of {len(req)} required skills ({', '.join(matched[:4]) if matched else 'none yet'})."
        ]
        if pref_hits:
            reasons.append(f"Bonus fit on preferred skills: {', '.join(pref_hits[:3])}.")
        if career_goal and any(tok in row["title"].lower() for tok in career_goal.lower().split()):
            reasons.append(f"Aligned with your target role: {career_goal}.")
        if missing:
            reasons.append(f"Learn {', '.join(missing[:3])} to strengthen eligibility.")

        results.append(
            {
                "id": row["slug"],
                "slug": row["slug"],
                "title": row["title"],
                "company": row["company"],
                "location": row["location"],
                "work_mode": row.get("work_mode", "Hybrid"),
                "stipend": row["stipend"],
                "duration": row["duration"],
                "eligibility": row.get("eligibility", "Engineering Students"),
                "deadline": row.get("deadline", "Sample Listing"),
                "apply_url": row.get("apply_url", ""),
                "category": row.get("category", "Engineering"),
                "is_demo": row.get("is_demo", True),
                "description": row["description"],
                "required_skills": req,
                "preferred_skills": pref,
                "matched_skills": matched,
                "skills_needing_improvement": needs_improvement,
                "missing_skills": missing,
                "reasons": reasons,
                "match_score": match_score,
            }
        )

    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results


def recommend_projects(
    skills: List[str],
    knowledge_gaps: List[str],
    career_goal: str,
    listings: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Rank real-world projects that reinforce existing skills and close knowledge gaps."""
    items = listings or PROJECTS
    df = pd.DataFrame(items)
    query_text = _build_student_corpus(skills + knowledge_gaps, [], career_goal)
    item_texts = [
        f"{row['title']} {row['domain']} {row['description']} {' '.join(row.get('required_skills', row.get('skills', [])))}"
        for _, row in df.iterrows()
    ]

    vectorizer = TfidfVectorizer(stop_words="english")
    matrix = vectorizer.fit_transform([query_text] + item_texts)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    gap_set = {g.lower() for g in knowledge_gaps}
    skill_set = {s.lower() for s in skills}
    results: List[Dict[str, Any]] = []

    for idx, row in df.iterrows():
        proj_skills = row.get("required_skills", row.get("skills", []))
        addresses_gaps = [s for s in proj_skills if any(s.lower() in g or g in s.lower() for g in gap_set)]
        matched_skills = [s for s in proj_skills if s.lower() in skill_set]
        relevance = float(np.round((0.65 * sims[idx] + 0.25 * (len(addresses_gaps) > 0) + 0.10 * (len(matched_skills) / max(len(proj_skills), 1))) * 100, 1))

        reason_parts = []
        if matched_skills:
            reason_parts.append(f"Builds on your skills ({', '.join(matched_skills[:3])})")
        if addresses_gaps:
            reason_parts.append(f"Directly addresses knowledge gaps in {', '.join(addresses_gaps)}")
        if not reason_parts:
            reason_parts.append(f"Expands your {career_goal} portfolio into {row['domain']}")

        results.append(
            {
                "id": row["slug"],
                "slug": row["slug"],
                "title": row["title"],
                "difficulty": row["difficulty"],
                "domain": row["domain"],
                "skills": proj_skills,
                "tech_stack": row.get("tech_stack", proj_skills),
                "duration": row["duration"],
                "description": row["description"],
                "learning_objectives": row.get("learning_objectives", []),
                "expected_outcome": row.get("expected_outcome", ""),
                "implementation_steps": row.get("implementation_steps", []),
                "resources": row.get("resources", []),
                "portfolio_value": row.get("portfolio_value", ""),
                "deliverables": row.get("deliverables", row.get("implementation_steps", [])[:3]),
                "addresses_gaps": addresses_gaps,
                "matched_skills": matched_skills,
                "recommendation_reason": ". ".join(reason_parts) + ".",
                "relevance_score": min(max(relevance, 18.0), 99.0),
            }
        )

    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    return results


def recommend_events(
    skills: List[str],
    interests: List[str],
    listings: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Rank hackathons, workshops, and technical events by relevance."""
    items = TECH_EVENTS if listings is None else listings
    if not items:
        return []
    student_tokens = {s.lower() for s in (skills + interests)}
    ranked: List[Dict[str, Any]] = []
    for evt in items:
        tag_hits = sum(1 for t in evt.get("tags", []) if t.lower() in student_tokens)
        ranked.append(
            {
                **evt,
                "id": evt["slug"],
                "type": evt.get("category", "Event"),
                "date": evt.get("event_date", ""),
                "relevance_tag_hits": tag_hits,
            }
        )
    ranked.sort(key=lambda x: x["relevance_tag_hits"], reverse=True)
    return ranked


def recommend_resources(
    skills: List[str],
    knowledge_gaps: List[str],
    career_goal: str,
    listings: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Recommend curated learning resources aligned to gaps, roadmap topics, and career goal."""
    items = LEARNING_RESOURCES if listings is None else listings
    if not items:
        return []
    gap_tokens = {g.lower() for g in knowledge_gaps}
    skill_tokens = {s.lower() for s in skills}
    goal_tokens = {t.lower() for t in career_goal.split()}
    role_spec = ROLE_SKILL_MAP.get(career_goal) or {}
    role_required = {s.lower() for s in role_spec.get("required", [])}
    role_preferred = {s.lower() for s in role_spec.get("preferred", [])}

    ranked: List[Dict[str, Any]] = []
    for res in items:
        res_skills = [s.lower() for s in res.get("skills", [])]
        topic_l = res["topic"].lower()
        gap_match = any(g in topic_l or topic_l in g or any(rs in g for rs in res_skills) for g in gap_tokens)
        goal_match = any(gt in res["title"].lower() or gt in res["subject"].lower() for gt in goal_tokens)
        skill_overlap = sum(1 for rs in res_skills if rs in skill_tokens)

        role_hits = sum(1 for rs in res_skills if rs in role_required) * 6 + sum(1 for rs in res_skills if rs in role_preferred) * 2
        priority = (40 if gap_match else 0) + (20 if goal_match else 0) + skill_overlap * 8 + min(role_hits, 30)
        reason = (
            f"Recommended to close your knowledge gap in {res['topic']}."
            if gap_match
            else f"Teaches skills used in {career_goal}." if role_hits
            else f"Supports your {career_goal} learning track ({res['subject']})."
        )
        ranked.append({**res, "priority": priority, "recommendation_reason": reason})

    ranked.sort(key=lambda x: x["priority"], reverse=True)
    return ranked


def calculate_readiness_score(
    skills: List[str],
    avg_assessment_score: float,
    has_resume: bool,
    knowledge_gaps: List[str],
) -> float:
    """Compute overall industry readiness score (0-100)."""
    skill_component = min(len(skills) * 4.0, 35.0)
    assessment_component = (avg_assessment_score / 100.0) * 40.0
    resume_component = 15.0 if has_resume else 0.0
    gap_penalty = min(len(knowledge_gaps) * 2.5, 10.0)
    raw = skill_component + assessment_component + resume_component + 10.0 - gap_penalty
    return float(np.round(np.clip(raw, 10.0, 100.0), 1))
