"""Shared Game-Based Assessment Engine supporting all 6 distinct game modes."""
import json
import re
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from ..data.game_challenges import GAME_TYPES_META
from ..models import AssessmentAttempt, AttemptResponse, GameChallenge, LearningRoadmap, RoadmapTopic, Student
from .ai_service import generate_learning_roadmap
from .gap_detection_service import analyze_student_knowledge_gaps
from .skill_profile_service import (
    award_xp_and_streak,
    evaluate_and_unlock_achievements,
    recompute_readiness,
)


def _normalize_code(line: str) -> str:
    return re.sub(r"\s+", " ", (line or "").strip())


def _normalize_text(val: Any) -> str:
    return re.sub(r"\s+", " ", str(val or "").strip().lower())


def list_games_overview(db: Session, student: Student) -> List[Dict[str, Any]]:
    """Return all 6 game types with challenge counts and student personal bests."""
    challenges = db.query(GameChallenge).filter(GameChallenge.is_active.is_(True)).all()
    attempts = db.query(AssessmentAttempt).filter(AssessmentAttempt.student_id == student.id).all()

    out = []
    for meta in GAME_TYPES_META:
        gt = meta["game_type"]
        gt_challenges = [c for c in challenges if c.game_type == gt]
        gt_attempts = [a for a in attempts if a.game_type == gt]
        best_score = max((a.score for a in gt_attempts), default=None)
        subjects = sorted({c.subject for c in gt_challenges})
        out.append(
            {
                **meta,
                "challenge_count": len(gt_challenges),
                "total_xp_available": sum(c.xp_reward for c in gt_challenges),
                "subjects": subjects,
                "attempts_count": len(gt_attempts),
                "personal_best": best_score,
            }
        )
    return out


def get_challenges_for_game(
    db: Session,
    game_type: str,
    subject: str | None = None,
    difficulty: str | None = None,
) -> List[Dict[str, Any]]:
    """Fetch sanitized challenges (never leaking answer solutions to client before submission)."""
    q = db.query(GameChallenge).filter(GameChallenge.game_type == game_type, GameChallenge.is_active.is_(True))
    if subject and subject != "All":
        q = q.filter(GameChallenge.subject == subject)
    if difficulty and difficulty != "All":
        q = q.filter(GameChallenge.difficulty == difficulty)
    rows = q.order_by(GameChallenge.level_number.asc(), GameChallenge.id.asc()).all()

    return [
        {
            "challenge_key": r.challenge_key,
            "game_type": r.game_type,
            "subject": r.subject,
            "topic": r.topic,
            "subtopic": r.subtopic,
            "difficulty": r.difficulty,
            "learning_objective": r.learning_objective,
            "xp_reward": r.xp_reward,
            "level_number": r.level_number,
            "payload": json.loads(r.payload_json),
            "hint": r.hint,
            "generated_by": r.generated_by,
        }
        for r in rows
    ]


def _evaluate_single_challenge(challenge: GameChallenge, submission: Dict[str, Any]) -> Dict[str, Any]:
    """Safely evaluate one challenge submission according to its specific game format."""
    sol = json.loads(challenge.solution_json)
    gt = challenge.game_type

    if gt in ("knowledge_quest", "brain_sprint", "pattern_cracker", "complexity_duel"):
        chosen = submission.get("selected_index")
        correct_idx = sol.get("correct_index")
        is_correct = chosen is not None and int(chosen) == int(correct_idx)
        return {
            "is_correct": is_correct,
            "partial_ratio": 1.0 if is_correct else 0.0,
            "expected": correct_idx,
        }

    if gt == "match_master":
        expected_pairs: Dict[str, str] = sol.get("pairs", {})
        user_pairs: Dict[str, str] = submission.get("pairs") or {}
        if not expected_pairs:
            return {"is_correct": False, "partial_ratio": 0.0, "expected": expected_pairs}
        hits = sum(1 for k, v in expected_pairs.items() if user_pairs.get(k) == v)
        ratio = hits / len(expected_pairs)
        return {
            "is_correct": hits == len(expected_pairs),
            "partial_ratio": ratio,
            "matched_pairs": hits,
            "total_pairs": len(expected_pairs),
            "expected": expected_pairs,
        }

    if gt == "debugging":
        selected_line = submission.get("selected_line")
        fixed_code = _normalize_code(submission.get("fixed_code", ""))
        buggy_line = sol.get("buggy_line")
        accepted = {_normalize_code(x) for x in sol.get("accepted_fixes", [])}
        line_ok = selected_line is not None and int(selected_line) == int(buggy_line)
        fix_ok = fixed_code in accepted
        ratio = (0.4 if line_ok else 0.0) + (0.6 if fix_ok else 0.0)
        return {
            "is_correct": line_ok and fix_ok,
            "partial_ratio": ratio,
            "line_correct": line_ok,
            "fix_correct": fix_ok,
            "expected": {"buggy_line": buggy_line, "sample_fix": sol.get("accepted_fixes", [""])[0]},
        }

    if gt == "threat_hunter":
        line_ok = submission.get("selected_line") is not None and int(submission["selected_line"]) == int(sol.get("vuln_line", -1))
        chosen = submission.get("selected_index")
        type_ok = chosen is not None and int(chosen) == int(sol.get("correct_index", -1))
        return {
            "is_correct": line_ok and type_ok,
            "partial_ratio": (0.5 if line_ok else 0.0) + (0.5 if type_ok else 0.0),
            "line_correct": line_ok,
            "type_correct": type_ok,
            "expected": {"vuln_line": sol.get("vuln_line"), "correct_index": sol.get("correct_index")},
        }

    if gt in ("escape_code", "output_oracle"):
        user_ans = _normalize_text(submission.get("answer", ""))
        accepted = {_normalize_text(x) for x in sol.get("accepted_answers", [])}
        is_correct = bool(user_ans) and user_ans in accepted
        return {
            "is_correct": is_correct,
            "partial_ratio": 1.0 if is_correct else 0.0,
            "expected": sol.get("accepted_answers", [""])[0],
        }

    if gt == "code_builder":
        expected_order: List[str] = sol.get("correct_order", [])
        user_order: List[str] = submission.get("ordered_ids") or []
        if not expected_order:
            return {"is_correct": False, "partial_ratio": 0.0, "expected": expected_order}
        pos_hits = sum(
            1 for idx, block_id in enumerate(expected_order)
            if idx < len(user_order) and user_order[idx] == block_id
        )
        ratio = pos_hits / len(expected_order)
        return {
            "is_correct": user_order == expected_order,
            "partial_ratio": ratio,
            "positions_correct": pos_hits,
            "total_blocks": len(expected_order),
            "expected": expected_order,
        }

    return {"is_correct": False, "partial_ratio": 0.0, "expected": None}


async def submit_game_session(
    db: Session,
    student: Student,
    game_type: str,
    responses_payload: List[Dict[str, Any]],
    total_time_seconds: int = 0,
    domain_label: str | None = None,
) -> Dict[str, Any]:
    """Evaluate a complete multi-challenge game session, record analytics, update skills & roadmap."""
    if not responses_payload:
        raise ValueError("No challenge responses submitted.")

    keys = [r["challenge_key"] for r in responses_payload]
    challenges_by_key = {
        c.challenge_key: c
        for c in db.query(GameChallenge).filter(GameChallenge.challenge_key.in_(keys)).all()
    }
    if not challenges_by_key:
        raise ValueError("Submitted challenges not found.")

    correct_count = 0
    incorrect_count = 0
    hints_used = 0
    total_ratio = 0.0
    xp_earned = 0
    consecutive_streak = 0
    max_streak = 0
    weak_topics: List[str] = []
    breakdown: List[Dict[str, Any]] = []
    eval_rows = []

    for item in responses_payload:
        ch = challenges_by_key.get(item["challenge_key"])
        if not ch:
            continue
        ev = _evaluate_single_challenge(ch, item)
        hint_used = bool(item.get("hint_used", False))
        time_spent = max(0, int(item.get("time_spent_seconds", 0)))
        if hint_used:
            hints_used += 1

        if ev["is_correct"]:
            correct_count += 1
            consecutive_streak += 1
            max_streak = max(max_streak, consecutive_streak)
            streak_mult = 1.0 + (0.25 * min(consecutive_streak - 1, 4) if game_type == "brain_sprint" else 0.0)
            hint_penalty = 0.8 if hint_used else 1.0
            earned = int(round(ch.xp_reward * streak_mult * hint_penalty))
            xp_earned += earned
        else:
            incorrect_count += 1
            consecutive_streak = 0
            weak_topics.append(ch.topic)
            if ev["partial_ratio"] > 0:
                xp_earned += int(round(ch.xp_reward * ev["partial_ratio"] * 0.4))

        total_ratio += ev["partial_ratio"]
        eval_rows.append((ch, ev, hint_used, time_spent, item))
        breakdown.append(
            {
                "challenge_key": ch.challenge_key,
                "topic": ch.topic,
                "subtopic": ch.subtopic,
                "difficulty": ch.difficulty,
                "is_correct": ev["is_correct"],
                "partial_ratio": round(ev["partial_ratio"] * 100, 1),
                "hint_used": hint_used,
                "explanation": ch.explanation,
                "expected": ev.get("expected"),
            }
        )

    attempted_total = len(eval_rows)
    if attempted_total == 0:
        raise ValueError("No valid challenges in submission.")

    accuracy = round((total_ratio / attempted_total) * 100.0, 1)
    # Speed bonus in Brain Sprint
    if game_type == "brain_sprint" and accuracy >= 60.0 and total_time_seconds > 0 and total_time_seconds <= 60:
        xp_earned += 20

    subjects = sorted({ch.subject for ch, *_ in eval_rows})
    topics = sorted({ch.topic for ch, *_ in eval_rows})
    primary_domain = domain_label or (subjects[0] if len(subjects) == 1 else f"{game_type.replace('_', ' ').title()}")

    attempt = AssessmentAttempt(
        student_id=student.id,
        domain=primary_domain,
        game_type=game_type,
        topic=topics[0] if topics else primary_domain,
        subtopic=eval_rows[0][0].subtopic,
        difficulty=eval_rows[0][0].difficulty if len({c.difficulty for c, *_ in eval_rows}) == 1 else "Mixed",
        score=accuracy,
        total_questions=attempted_total,
        correct_answers=correct_count,
        incorrect_answers=incorrect_count,
        accuracy=accuracy,
        time_taken_seconds=total_time_seconds,
        hints_used=hints_used,
        xp_earned=xp_earned,
        completion_status="completed",
        weak_topics_json=json.dumps(list(dict.fromkeys(weak_topics))),
        breakdown_json=json.dumps(breakdown),
    )
    db.add(attempt)
    db.flush()

    for ch, ev, hint_used, time_spent, raw_item in eval_rows:
        db.add(
            AttemptResponse(
                attempt_id=attempt.id,
                student_id=student.id,
                challenge_key=ch.challenge_key,
                topic=ch.topic,
                subtopic=ch.subtopic,
                difficulty=ch.difficulty,
                is_correct=ev["is_correct"],
                time_spent_seconds=time_spent,
                hint_used=hint_used,
                submitted_answer_json=json.dumps(raw_item),
            )
        )

    award_xp_and_streak(
        db,
        student,
        xp_delta=xp_earned,
        source=f"game:{game_type}",
        description=f"Completed {game_type.replace('_', ' ').title()} ({accuracy}% accuracy)",
        minutes_spent=max(2, total_time_seconds // 60 or 3),
        activity_type="game_assessment",
    )

    # Knowledge-Gap Analysis + Central Skill Profile Update
    gap_report = await analyze_student_knowledge_gaps(db, student, use_llm_summary=False)

    # Adaptive Learning Roadmap Update when weak topics exist
    remedial_roadmap = None
    unique_weak = list(dict.fromkeys(weak_topics))
    if unique_weak:
        generated = await generate_learning_roadmap(
            student_name=student.full_name,
            target_role=student.career_goal,
            skills=json.loads(student.skills_json or "[]"),
            knowledge_gaps=unique_weak,
            is_remedial=True,
            branch=student.branch,
            semester=student.semester,
        )
        rm = LearningRoadmap(
            student_id=student.id,
            title=f"Adaptive Remedial Plan: {', '.join(unique_weak[:2])}",
            subject=primary_domain,
            target_role=student.career_goal,
            is_remedial=True,
            total_topics=len(generated["steps"]),
            completed_topics=0,
            adaptation_reason=f"Triggered automatically after {game_type} assessment ({accuracy}% score).",
            steps_json=json.dumps(generated["steps"]),
            generated_by=generated["generated_by"],
        )
        db.add(rm)
        db.flush()
        for step in generated["steps"]:
            db.add(
                RoadmapTopic(
                    roadmap_id=rm.id,
                    student_id=student.id,
                    sequence_order=step.get("sequence_order", step.get("week", 1)),
                    subject=step.get("subject", primary_domain),
                    topic=step["topic"],
                    subtopics_json=json.dumps(step.get("subtopics", [])),
                    difficulty=step.get("difficulty", "Beginner"),
                    prerequisites_json=json.dumps(step.get("prerequisites", [])),
                    learning_objectives_json=json.dumps(step.get("learning_objectives", [])),
                    resources_json=json.dumps(step.get("resources", [])),
                    estimated_hours=float(step.get("estimated_hours", 4.0)),
                    status=step.get("status", "pending"),
                    is_remedial=True,
                    priority_score=float(step.get("priority_score", 90.0)),
                    milestone=step.get("milestone", ""),
                )
            )
        remedial_roadmap = {"id": rm.id, "title": rm.title, "steps": generated["steps"]}

    unlocked = evaluate_and_unlock_achievements(db, student)
    readiness = recompute_readiness(db, student)
    db.commit()
    db.refresh(student)

    return {
        "attempt_id": attempt.id,
        "game_type": game_type,
        "domain": primary_domain,
        "score": accuracy,
        "accuracy": accuracy,
        "correct_answers": correct_count,
        "incorrect_answers": incorrect_count,
        "total_questions": attempted_total,
        "max_streak": max_streak,
        "hints_used": hints_used,
        "time_taken_seconds": total_time_seconds,
        "xp_earned": xp_earned,
        "weak_topics": unique_weak,
        "breakdown": breakdown,
        "knowledge_gap_report": gap_report,
        "remedial_roadmap": remedial_roadmap,
        "newly_unlocked_achievements": unlocked,
        "updated_readiness_score": readiness,
        "total_xp": student.xp_points,
        "level": student.level,
    }
