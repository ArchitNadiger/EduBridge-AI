"""Shared Admin services: challenge/quiz validation, slug generation, audit logs, and dataset history."""
import csv
import io
import json
import re
import uuid
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from ..models import (
    AdminAuditLog,
    AdminUser,
    DatasetHistory,
    GameChallenge,
    LearningResource,
    QuizQuestion,
)

VALID_GAME_TYPES = {
    "knowledge_quest",
    "match_master",
    "debugging",
    "brain_sprint",
    "escape_code",
    "code_builder",
    "pattern_cracker",
    "complexity_duel",
    "output_oracle",
    "threat_hunter",
}


def slugify(text: str, prefix: str = "item") -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    base = cleaned[:72] if cleaned else prefix
    suffix = uuid.uuid4().hex[:6]
    return f"{base}-{suffix}"


def record_audit_log(
    db: Session,
    admin: Optional[AdminUser],
    admin_email: str,
    action: str,
    entity_type: str,
    entity_id: Any = "",
    summary: str = "",
) -> None:
    """Persist an admin audit event without ever storing sensitive secrets/tokens/passwords."""
    db.add(
        AdminAuditLog(
            admin_id=admin.id if admin else None,
            admin_email=admin_email,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id or ""),
            summary=summary[:500],
        )
    )


def record_dataset_history(
    db: Session,
    admin_email: str,
    dataset_type: str,
    action: str,
    record_count: int = 1,
    detail: str = "",
) -> None:
    db.add(
        DatasetHistory(
            admin_email=admin_email,
            dataset_type=dataset_type,
            action=action,
            record_count=record_count,
            detail=detail[:500],
        )
    )


def validate_challenge_structure(game_type: str, payload: Dict[str, Any], solution: Dict[str, Any]) -> None:
    """Validate game-specific payload & solution structures to protect existing game engines."""
    if game_type not in VALID_GAME_TYPES:
        raise ValueError(f"Unsupported game_type '{game_type}'. Must be one of: {', '.join(sorted(VALID_GAME_TYPES))}.")
    if not isinstance(payload, dict) or not isinstance(solution, dict):
        raise ValueError("Both payload and solution must be JSON objects.")

    if game_type in ("knowledge_quest", "brain_sprint", "pattern_cracker", "complexity_duel"):
        if not str(payload.get("prompt", "")).strip():
            raise ValueError(f"{game_type}: payload.prompt is required.")
        options = payload.get("options")
        if not isinstance(options, list) or len(options) < 2 or not all(str(o).strip() for o in options):
            raise ValueError(f"{game_type}: payload.options must be a list of at least 2 non-empty options.")
        idx = solution.get("correct_index")
        if not isinstance(idx, int) or idx < 0 or idx >= len(options):
            raise ValueError(f"{game_type}: solution.correct_index must be a valid index in options (0..{len(options)-1}).")

    elif game_type == "match_master":
        left_items = payload.get("left_items")
        right_items = payload.get("right_items")
        pairs = solution.get("pairs")
        if not isinstance(left_items, list) or len(left_items) < 2:
            raise ValueError("match_master: payload.left_items must have at least 2 items ({id, text}).")
        if not isinstance(right_items, list) or len(right_items) < 2:
            raise ValueError("match_master: payload.right_items must have at least 2 items ({id, text}).")
        left_ids = {str(i.get("id", "")).strip() for i in left_items if isinstance(i, dict) and str(i.get("id", "")).strip()}
        right_ids = {str(i.get("id", "")).strip() for i in right_items if isinstance(i, dict) and str(i.get("id", "")).strip()}
        if len(left_ids) != len(left_items) or len(right_ids) != len(right_items):
            raise ValueError("match_master: every left/right item must be an object with a unique non-empty 'id' and 'text'.")
        if not isinstance(pairs, dict) or not pairs:
            raise ValueError("match_master: solution.pairs must be a non-empty mapping of left_id -> right_id.")
        for lk, rv in pairs.items():
            if lk not in left_ids or rv not in right_ids:
                raise ValueError(f"match_master: invalid pair mapping '{lk}' -> '{rv}'.")

    elif game_type == "debugging":
        code_lines = payload.get("code_lines")
        if not isinstance(code_lines, list) or len(code_lines) < 2:
            raise ValueError("debugging: payload.code_lines must have at least 2 code lines.")
        buggy_line = solution.get("buggy_line")
        if not isinstance(buggy_line, int) or buggy_line < 1 or buggy_line > len(code_lines):
            raise ValueError(f"debugging: solution.buggy_line must be an integer between 1 and {len(code_lines)}.")
        fixes = solution.get("accepted_fixes")
        if not isinstance(fixes, list) or not fixes or not all(str(f).strip() for f in fixes):
            raise ValueError("debugging: solution.accepted_fixes must be a non-empty list of valid corrected lines.")

    elif game_type == "threat_hunter":
        code_lines = payload.get("code_lines")
        opts = payload.get("vuln_options")
        if not isinstance(code_lines, list) or len(code_lines) < 2:
            raise ValueError("threat_hunter: payload.code_lines must have at least 2 lines.")
        if not isinstance(opts, list) or len(opts) < 2:
            raise ValueError("threat_hunter: payload.vuln_options must list at least 2 vulnerability types.")
        vl, ci = solution.get("vuln_line"), solution.get("correct_index")
        if not isinstance(vl, int) or vl < 1 or vl > len(code_lines):
            raise ValueError(f"threat_hunter: solution.vuln_line must be between 1 and {len(code_lines)}.")
        if not isinstance(ci, int) or ci < 0 or ci >= len(opts):
            raise ValueError("threat_hunter: solution.correct_index must be a valid index into vuln_options.")

    elif game_type in ("escape_code", "output_oracle"):
        if game_type == "escape_code" and not str(payload.get("terminal_snippet", "")).strip() and not str(payload.get("story", "")).strip():
            raise ValueError("escape_code: payload.terminal_snippet or payload.story is required.")
        if game_type == "output_oracle" and not str(payload.get("code", "")).strip():
            raise ValueError("output_oracle: payload.code is required.")
        accepted = solution.get("accepted_answers")
        if not isinstance(accepted, list) or not accepted or not all(str(a).strip() for a in accepted):
            raise ValueError("escape_code: solution.accepted_answers must be a non-empty list of accepted answers.")

    elif game_type == "code_builder":
        blocks = payload.get("blocks")
        if not isinstance(blocks, list) or len(blocks) < 2:
            raise ValueError("code_builder: payload.blocks must contain at least 2 block objects ({id, code}).")
        block_ids = [str(b.get("id", "")).strip() for b in blocks if isinstance(b, dict) and str(b.get("id", "")).strip()]
        if len(block_ids) != len(blocks):
            raise ValueError("code_builder: every block must contain a unique 'id' and 'code'.")
        order = solution.get("correct_order")
        if not isinstance(order, list) or set(order) != set(block_ids) or len(order) != len(block_ids):
            raise ValueError("code_builder: solution.correct_order must contain a permutation of all block IDs.")


def validate_quiz_structure(options: List[str], correct_index: int) -> None:
    if not isinstance(options, list) or len(options) < 2 or not all(str(o).strip() for o in options):
        raise ValueError("Quiz question must have at least 2 non-empty answer options.")
    if not isinstance(correct_index, int) or correct_index < 0 or correct_index >= len(options):
        raise ValueError(f"correct_index must be between 0 and {len(options)-1}.")


def serialize_challenge(c: GameChallenge) -> Dict[str, Any]:
    try:
        payload = json.loads(c.payload_json or "{}")
    except json.JSONDecodeError:
        payload = {}
    try:
        solution = json.loads(c.solution_json or "{}")
    except json.JSONDecodeError:
        solution = {}
    return {
        "id": c.id,
        "challenge_key": c.challenge_key,
        "game_type": c.game_type,
        "subject": c.subject,
        "topic": c.topic,
        "subtopic": c.subtopic or "",
        "difficulty": c.difficulty,
        "learning_objective": c.learning_objective or "",
        "xp_reward": c.xp_reward,
        "level_number": c.level_number,
        "payload": payload,
        "solution": solution,
        "explanation": c.explanation or "",
        "hint": c.hint or "",
        "generated_by": c.generated_by or "Admin Portal",
        "is_active": True if c.is_active is None else bool(c.is_active),
        "created_at": c.created_at.isoformat() if c.created_at else None,
        "updated_at": c.updated_at.isoformat() if c.updated_at else None,
    }


def serialize_quiz(q: QuizQuestion) -> Dict[str, Any]:
    try:
        options = json.loads(q.options_json or "[]")
    except json.JSONDecodeError:
        options = []
    return {
        "id": q.id,
        "question_key": q.question_key,
        "domain": q.domain,
        "topic": q.topic,
        "subtopic": q.subtopic or "",
        "difficulty": q.difficulty,
        "xp": q.xp,
        "question": q.question,
        "options": options,
        "correct_index": q.correct_index,
        "explanation": q.explanation or "",
        "skill_tag": q.skill_tag or "",
        "is_active": True if q.is_active is None else bool(q.is_active),
        "created_at": q.created_at.isoformat() if q.created_at else None,
        "updated_at": q.updated_at.isoformat() if q.updated_at else None,
    }


def parse_import_rows(dataset_type: str, fmt: str, content: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Parse JSON or CSV text into candidate row dicts plus parsing error messages."""
    errors: List[str] = []
    rows: List[Dict[str, Any]] = []
    if fmt == "json":
        try:
            parsed = json.loads(content)
            if isinstance(parsed, dict) and isinstance(parsed.get("items"), list):
                parsed = parsed["items"]
            if not isinstance(parsed, list):
                return [], ["JSON import must be a list of objects or {'items': [...]}."]
            for idx, item in enumerate(parsed, start=1):
                if not isinstance(item, dict):
                    errors.append(f"Row {idx}: expected JSON object.")
                else:
                    rows.append(item)
        except json.JSONDecodeError as exc:
            return [], [f"Invalid JSON: {exc}"]
    else:
        reader = csv.DictReader(io.StringIO(content.strip()))
        if not reader.fieldnames:
            return [], ["CSV import requires a header row."]
        for idx, raw in enumerate(reader, start=1):
            item: Dict[str, Any] = dict(raw)
            if dataset_type == "game_challenges":
                for col in ("payload", "solution"):
                    if isinstance(item.get(col), str):
                        try:
                            item[col] = json.loads(item[col])
                        except json.JSONDecodeError as exc:
                            errors.append(f"Row {idx}: invalid JSON in '{col}': {exc}")
                            item[col] = None
                for int_col, default_val in (("xp_reward", 30), ("level_number", 1)):
                    try:
                        item[int_col] = int(item.get(int_col) or default_val)
                    except ValueError:
                        errors.append(f"Row {idx}: '{int_col}' must be an integer.")
                if "is_active" in item:
                    item["is_active"] = str(item["is_active"]).strip().lower() not in ("0", "false", "no")
            elif dataset_type == "quiz_questions":
                if isinstance(item.get("options"), str):
                    raw_opts = item["options"].strip()
                    if raw_opts.startswith("["):
                        try:
                            item["options"] = json.loads(raw_opts)
                        except json.JSONDecodeError as exc:
                            errors.append(f"Row {idx}: invalid JSON in 'options': {exc}")
                            item["options"] = []
                    else:
                        item["options"] = [o.strip() for o in raw_opts.split("|") if o.strip()]
                for int_col, default_val in (("xp", 25), ("correct_index", 0)):
                    try:
                        item[int_col] = int(item.get(int_col) if item.get(int_col) not in (None, "") else default_val)
                    except ValueError:
                        errors.append(f"Row {idx}: '{int_col}' must be an integer.")
                if "is_active" in item:
                    item["is_active"] = str(item["is_active"]).strip().lower() not in ("0", "false", "no")
            elif dataset_type == "learning_resources":
                if isinstance(item.get("skills"), str):
                    raw_sk = item["skills"].strip()
                    if raw_sk.startswith("["):
                        try:
                            item["skills"] = json.loads(raw_sk)
                        except json.JSONDecodeError:
                            item["skills"] = [s.strip() for s in raw_sk.split(",") if s.strip()]
                    else:
                        item["skills"] = [s.strip() for s in raw_sk.split("|" if "|" in raw_sk else ",") if s.strip()]
                if "is_published" in item:
                    item["is_published"] = str(item["is_published"]).strip().lower() not in ("0", "false", "no")
            rows.append(item)
    return rows, errors


def check_existing_keys(db: Session, dataset_type: str, keys: List[str]) -> set[str]:
    cleaned = [k for k in keys if k]
    if not cleaned:
        return set()
    if dataset_type == "game_challenges":
        return {r[0] for r in db.query(GameChallenge.challenge_key).filter(GameChallenge.challenge_key.in_(cleaned)).all()}
    if dataset_type == "quiz_questions":
        return {r[0] for r in db.query(QuizQuestion.question_key).filter(QuizQuestion.question_key.in_(cleaned)).all()}
    return {r[0] for r in db.query(LearningResource.slug).filter(LearningResource.slug.in_(cleaned)).all()}
