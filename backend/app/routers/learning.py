"""Personalized & Adaptive Learning Roadmaps and Curated Learning Resources endpoints."""
import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import get_current_student
from ..database import get_db
from ..models import (
    GameChallenge,
    LearningRoadmap,
    LearningResource,
    RoadmapTopic,
    Student,
    StudentResourceProgress,
    TopicPerformance,
)
from ..schemas import ResourceToggleRequest, RoadmapRequest, RoadmapTopicStatusUpdate
from ..services.ai_service import generate_learning_roadmap
from ..services.ml_service import recommend_resources
from ..services.skill_profile_service import (
    award_xp_and_streak,
    evaluate_and_unlock_achievements,
    recompute_readiness,
)
from .helpers import loads_list

router = APIRouter(prefix="/api", tags=["Learning Roadmaps & Resources"])


def _serialize_topic(t: RoadmapTopic) -> dict:
    return {
        "id": t.id,
        "roadmap_id": t.roadmap_id,
        "sequence_order": t.sequence_order,
        "week": t.sequence_order,
        "subject": t.subject,
        "topic": t.topic,
        "subtopics": loads_list(t.subtopics_json),
        "difficulty": t.difficulty,
        "prerequisites": loads_list(t.prerequisites_json),
        "learning_objectives": loads_list(t.learning_objectives_json),
        "resources": loads_list(t.resources_json),
        "estimated_hours": t.estimated_hours,
        "status": t.status,
        "is_remedial": t.is_remedial,
        "priority_score": t.priority_score,
        "milestone": t.milestone,
        "completed_at": t.completed_at.isoformat() if t.completed_at else None,
    }


@router.get("/roadmaps")
def list_roadmaps(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    rows = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.student_id == current_student.id)
        .order_by(LearningRoadmap.created_at.desc())
        .all()
    )
    out = []
    for r in rows:
        topics = (
            db.query(RoadmapTopic)
            .filter(RoadmapTopic.roadmap_id == r.id)
            .order_by(RoadmapTopic.sequence_order.asc())
            .all()
        )
        serialized_topics = [_serialize_topic(t) for t in topics]
        steps = serialized_topics if serialized_topics else json.loads(r.steps_json or "[]")
        completed_count = sum(1 for s in steps if s.get("status") in ("done", "completed"))
        out.append(
            {
                "id": r.id,
                "title": r.title,
                "subject": r.subject,
                "target_role": r.target_role,
                "is_remedial": r.is_remedial,
                "generated_by": r.generated_by,
                "adaptation_reason": r.adaptation_reason,
                "total_topics": len(steps),
                "completed_topics": completed_count,
                "progress_percent": round((completed_count / max(len(steps), 1)) * 100, 1),
                "steps": steps,
                "topics": serialized_topics,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
        )
    return {"roadmaps": out}


@router.post("/roadmaps/generate")
async def create_roadmap(
    payload: RoadmapRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    target_role = payload.target_role or current_student.career_goal
    skills = loads_list(current_student.skills_json)
    gaps = payload.focus_gaps or loads_list(current_student.knowledge_gaps_json)

    # Pull actual topic proficiency levels to avoid repeating mastered concepts
    topic_perfs = db.query(TopicPerformance).filter(TopicPerformance.student_id == current_student.id).all()
    prof_map = {tp.topic: tp.classification for tp in topic_perfs}

    generated = await generate_learning_roadmap(
        student_name=current_student.full_name,
        target_role=target_role,
        skills=skills,
        knowledge_gaps=gaps,
        is_remedial=payload.is_remedial,
        branch=current_student.branch,
        semester=current_student.semester,
        proficiency_map=prof_map,
    )

    title = (
        f"Remedial Roadmap: {', '.join(gaps[:2])}"
        if payload.is_remedial and gaps
        else f"{target_role} — Personalized Roadmap"
    )

    roadmap = LearningRoadmap(
        student_id=current_student.id,
        title=title,
        subject=target_role,
        target_role=target_role,
        is_remedial=payload.is_remedial,
        total_topics=len(generated["steps"]),
        completed_topics=0,
        adaptation_reason=generated.get("adaptation_reason", ""),
        steps_json=json.dumps(generated["steps"]),
        generated_by=generated["generated_by"],
    )
    db.add(roadmap)
    db.flush()

    topic_rows = []
    for idx, step in enumerate(generated["steps"]):
        tr = RoadmapTopic(
            roadmap_id=roadmap.id,
            student_id=current_student.id,
            sequence_order=step.get("sequence_order", step.get("week", idx + 1)),
            subject=step.get("subject", target_role),
            topic=step["topic"],
            subtopics_json=json.dumps(step.get("subtopics", [])),
            difficulty=step.get("difficulty", "Intermediate"),
            prerequisites_json=json.dumps(step.get("prerequisites", [])),
            learning_objectives_json=json.dumps(step.get("learning_objectives", [])),
            resources_json=json.dumps(step.get("resources", [])),
            estimated_hours=float(step.get("estimated_hours", 4.0)),
            status=step.get("status", "pending"),
            is_remedial=bool(step.get("is_remedial", payload.is_remedial)),
            priority_score=float(step.get("priority_score", 70.0)),
            milestone=step.get("milestone", ""),
        )
        db.add(tr)
        topic_rows.append(tr)

    db.commit()
    for tr in topic_rows:
        db.refresh(tr)

    return {
        "id": roadmap.id,
        "title": roadmap.title,
        "target_role": roadmap.target_role,
        "is_remedial": roadmap.is_remedial,
        "generated_by": roadmap.generated_by,
        "adaptation_reason": roadmap.adaptation_reason,
        "steps": [_serialize_topic(t) for t in topic_rows],
    }


@router.patch("/roadmaps/{roadmap_id}/step/{week}")
def toggle_roadmap_step(
    roadmap_id: int,
    week: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    roadmap = (
        db.query(LearningRoadmap)
        .filter(LearningRoadmap.id == roadmap_id, LearningRoadmap.student_id == current_student.id)
        .first()
    )
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found")

    topic_row = (
        db.query(RoadmapTopic)
        .filter(RoadmapTopic.roadmap_id == roadmap.id, RoadmapTopic.sequence_order == week)
        .first()
    )
    steps = json.loads(roadmap.steps_json or "[]")
    updated = False
    became_done = False

    for step in steps:
        if step.get("week") == week or step.get("sequence_order") == week:
            is_currently_done = step.get("status") in ("done", "completed")
            new_status = "in_progress" if is_currently_done else "completed"
            step["status"] = new_status
            updated = True
            became_done = not is_currently_done
            break

    if topic_row:
        is_currently_done = topic_row.status in ("done", "completed")
        topic_row.status = "in_progress" if is_currently_done else "completed"
        topic_row.completed_at = None if is_currently_done else datetime.now(timezone.utc)
        updated = True
        became_done = not is_currently_done

    if not updated:
        raise HTTPException(status_code=404, detail="Roadmap week not found")

    roadmap.steps_json = json.dumps(steps)
    if became_done:
        award_xp_and_streak(
            db,
            current_student,
            25,
            "roadmap",
            f"Completed roadmap topic #{week}",
            minutes_spent=15,
            activity_type="roadmap_completed",
        )
    evaluate_and_unlock_achievements(db, current_student)
    recompute_readiness(db, current_student)
    db.commit()
    return {"id": roadmap.id, "steps": steps, "xp_points": current_student.xp_points}


@router.patch("/roadmaps/{roadmap_id}/topics/{topic_id}")
def update_roadmap_topic_status(
    roadmap_id: int,
    topic_id: int,
    payload: RoadmapTopicStatusUpdate,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    topic_row = (
        db.query(RoadmapTopic)
        .filter(
            RoadmapTopic.id == topic_id,
            RoadmapTopic.roadmap_id == roadmap_id,
            RoadmapTopic.student_id == current_student.id,
        )
        .first()
    )
    if not topic_row:
        raise HTTPException(status_code=404, detail="Roadmap topic not found")

    prev = topic_row.status
    topic_row.status = payload.status
    topic_row.completed_at = datetime.now(timezone.utc) if payload.status == "completed" else None

    if prev != "completed" and payload.status == "completed":
        award_xp_and_streak(
            db,
            current_student,
            30,
            "roadmap",
            f"Completed topic: {topic_row.topic}",
            minutes_spent=20,
            activity_type="roadmap_completed",
        )
    evaluate_and_unlock_achievements(db, current_student)
    recompute_readiness(db, current_student)
    db.commit()
    return _serialize_topic(topic_row)


@router.get("/roadmaps/topics/{topic_id}")
def get_topic_learning_detail(
    topic_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    topic_row = (
        db.query(RoadmapTopic)
        .filter(RoadmapTopic.id == topic_id, RoadmapTopic.student_id == current_student.id)
        .first()
    )
    if not topic_row:
        raise HTTPException(status_code=404, detail="Topic not found")

    topic_words = {w.lower() for w in topic_row.topic.split() if len(w) > 3}
    all_res = db.query(LearningResource).all()
    matched_resources = []
    for r in all_res:
        hay = f"{r.title} {r.topic} {r.subject} {r.skills_json}".lower()
        if any(w in hay for w in topic_words) or r.subject.lower() in topic_row.subject.lower():
            matched_resources.append(
                {
                    "id": r.id,
                    "slug": r.slug,
                    "title": r.title,
                    "topic": r.topic,
                    "resource_type": r.resource_type,
                    "difficulty": r.difficulty,
                    "source": r.source,
                    "url": r.url,
                    "description": r.description,
                }
            )

    challenges = db.query(GameChallenge).all()
    related_games = []
    for c in challenges:
        hay = f"{c.subject} {c.topic} {c.subtopic}".lower()
        if any(w in hay for w in topic_words):
            related_games.append(
                {
                    "challenge_key": c.challenge_key,
                    "game_type": c.game_type,
                    "topic": c.topic,
                    "difficulty": c.difficulty,
                    "xp_reward": c.xp_reward,
                }
            )

    return {
        "topic": _serialize_topic(topic_row),
        "matched_resources": matched_resources[:6],
        "related_challenges": related_games[:6],
    }


@router.get("/resources")
def get_learning_resources(
    resource_type: str | None = None,
    difficulty: str | None = None,
    subject: str | None = None,
    cost: str | None = None,
    skill: str | None = None,
    role: str | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    skills = loads_list(current_student.skills_json)
    gaps = loads_list(current_student.knowledge_gaps_json)
    total_db_res = db.query(LearningResource).count()
    published_rows = (
        db.query(LearningResource).filter(LearningResource.is_published.is_(True)).all()
        if total_db_res > 0
        else []
    )
    listings_data = (
        [
            {
                "slug": r.slug,
                "title": r.title,
                "subject": r.subject,
                "topic": r.topic,
                "resource_type": r.resource_type,
                "difficulty": r.difficulty,
                "source": r.source,
                "url": r.url,
                "cost": r.cost or "Free",
                "description": r.description,
                "skills": loads_list(r.skills_json),
            }
            for r in published_rows
        ]
        if total_db_res > 0
        else None
    )
    ranked = recommend_resources(skills, gaps, current_student.career_goal, listings=listings_data)

    db_rows = {r.slug: r.id for r in published_rows} if total_db_res > 0 else {r.slug: r.id for r in db.query(LearningResource).all()}
    progress_map = {
        p.resource_id: p
        for p in db.query(StudentResourceProgress)
        .filter(StudentResourceProgress.student_id == current_student.id)
        .all()
    }

    role_skill_set = set()
    if role and role != "All":
        from ..data.catalog import ROLE_SKILL_MAP

        spec = ROLE_SKILL_MAP.get(role) or {}
        role_skill_set = {x.lower() for x in spec.get("required", []) + spec.get("preferred", [])}

    facets = {
        "types": sorted({i["resource_type"] for i in ranked}),
        "subjects": sorted({i["subject"] for i in ranked}),
        "costs": sorted({i.get("cost", "Free") for i in ranked}),
        "total": len(ranked),
    }

    out = []
    for item in ranked:
        item.setdefault("cost", "Free")
        if resource_type and resource_type != "All" and item["resource_type"] != resource_type:
            continue
        if difficulty and difficulty != "All" and item["difficulty"] != difficulty:
            continue
        if subject and subject != "All" and item["subject"] != subject:
            continue
        if cost and cost != "All" and not item["cost"].lower().startswith(cost.lower()):
            continue
        if skill and skill.lower() not in [x.lower() for x in item.get("skills", [])]:
            continue
        if role_skill_set and not (role_skill_set & {x.lower() for x in item.get("skills", [])}):
            continue
        if search:
            q = search.lower()
            hay = f"{item['title']} {item['topic']} {item['description']} {' '.join(item.get('skills', []))} {item['source']}".lower()
            if q not in hay:
                continue
        res_id = db_rows.get(item["slug"])
        prog = progress_map.get(res_id) if res_id else None
        out.append(
            {
                **item,
                "id": res_id,
                "is_saved": bool(prog.is_saved) if prog else False,
                "is_completed": bool(prog.is_completed) if prog else False,
            }
        )
    return {"resources": out, "facets": facets}


@router.post("/resources/{resource_id}/toggle")
def toggle_resource_progress(
    resource_id: int,
    payload: ResourceToggleRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    res = db.query(LearningResource).filter(LearningResource.id == resource_id).first()
    if not res:
        raise HTTPException(status_code=404, detail="Learning resource not found")

    prog = (
        db.query(StudentResourceProgress)
        .filter(
            StudentResourceProgress.student_id == current_student.id,
            StudentResourceProgress.resource_id == resource_id,
        )
        .first()
    )
    if not prog:
        prog = StudentResourceProgress(student_id=current_student.id, resource_id=resource_id)
        db.add(prog)

    was_completed = prog.is_completed
    if payload.is_saved is not None:
        prog.is_saved = payload.is_saved
    if payload.is_completed is not None:
        prog.is_completed = payload.is_completed
        prog.completed_at = datetime.now(timezone.utc) if payload.is_completed else None

    if not was_completed and prog.is_completed:
        award_xp_and_streak(
            db,
            current_student,
            15,
            "resource",
            f"Completed learning resource: {res.title}",
            minutes_spent=15,
            activity_type="resource_completed",
        )
    db.commit()
    return {
        "resource_id": resource_id,
        "is_saved": prog.is_saved,
        "is_completed": prog.is_completed,
        "xp_points": current_student.xp_points,
    }
