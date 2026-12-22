"""Resume upload, PyMuPDF extraction, NLP skill review, reprocessing, and privacy deletion."""
import json
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..auth import get_current_student
from ..database import get_db
from ..models import ExtractedResumeSkill, ResumeRecord, Student
from ..schemas import ResumeSkillReviewRequest, ResumeTextFallbackRequest
from ..services.resume_service import (
    analyze_resume_skill_gaps,
    ats_breakdown,
    compute_ats_score,
    extract_resume_sections,
    extract_skills_nlp,
    extract_text_from_pdf,
    save_resume_privately,
    validate_pdf_upload,
)
from ..services.skill_profile_service import (
    award_xp_and_streak,
    evaluate_and_unlock_achievements,
    recompute_readiness,
    sync_student_skill_list,
    upsert_student_skill,
)
from ..services.skill_normalizer import canonicalize, dedupe_canonical
from .helpers import loads_list

router = APIRouter(prefix="/api/resumes", tags=["Resume Processing & Skill Extraction"])


def _process_and_store_resume(
    db: Session,
    student: Student,
    filename: str,
    text: str,
    stored_path: str,
    file_size_bytes: int,
) -> dict:
    extracted_skills = extract_skills_nlp(text)
    sections = extract_resume_sections(text, extracted_skills)
    breakdown = ats_breakdown(text, extracted_skills)
    ats_score = breakdown["total"]
    feedback = [c["tip"] for c in breakdown["components"].values() if c["tip"]] + breakdown["notes"]
    sections["ats_breakdown"] = breakdown
    profile_skills = loads_list(student.skills_json)
    gap_analysis = analyze_resume_skill_gaps(extracted_skills, profile_skills, student.career_goal)
    # Re-uploading the same text must not farm XP.
    is_duplicate = (
        db.query(ResumeRecord.id)
        .filter(ResumeRecord.student_id == student.id, ResumeRecord.extracted_text == text[:12000])
        .first()
        is not None
    )

    record = ResumeRecord(
        student_id=student.id,
        filename=filename,
        stored_path=stored_path,
        file_size_bytes=file_size_bytes,
        processing_status="needs_review" if extracted_skills else "processed",
        extracted_text=text[:12000],
        extracted_skills_json=json.dumps(extracted_skills),
        parsed_sections_json=json.dumps(sections),
        ats_feedback_json=json.dumps(feedback),
        ats_score=ats_score,
    )
    db.add(record)
    db.flush()

    review_rows = []
    for item in sections.get("skill_details", []):
        row = ExtractedResumeSkill(
            resume_id=record.id,
            student_id=student.id,
            skill_name=item["skill_name"],
            category=item["category"],
            context_snippet=item["context_snippet"],
            status="pending_review",
        )
        db.add(row)
        review_rows.append(item)

    if not is_duplicate:
        award_xp_and_streak(
            db,
            student,
            30,
            "resume",
            f"Uploaded & analyzed resume: {filename}",
            minutes_spent=5,
            activity_type="resume_uploaded",
        )
    evaluate_and_unlock_achievements(db, student)
    recompute_readiness(db, student)
    db.commit()
    db.refresh(record)

    return {
        "resume_id": record.id,
        "filename": record.filename,
        "processing_status": record.processing_status,
        "extracted_skills": extracted_skills,
        "skill_details": review_rows,
        "parsed_sections": sections,
        "ats_score": ats_score,
        "feedback": feedback,
        "skill_gaps": gap_analysis,
        "text_preview": text[:500],
        "merged_profile_skills": profile_skills,
        "is_duplicate_upload": is_duplicate,
    }


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    raw_bytes = await file.read()
    filename = file.filename or "resume.pdf"

    try:
        validate_pdf_upload(filename, raw_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    try:
        text, page_count = extract_text_from_pdf(raw_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse PDF with PyMuPDF: {exc}")

    # Detect scanned or image-only PDFs gracefully instead of silently returning empty results
    if not text or len(text.strip()) < 25:
        raise HTTPException(
            status_code=422,
            detail=(
                f"PyMuPDF inspected {page_count} page(s) in '{filename}' but found little/no selectable text. "
                "This PDF appears to be scanned or image-based. Please export a text-based PDF or use the "
                "Paste Resume Text fallback option."
            ),
        )

    stored_path = save_resume_privately(current_student.id, filename, raw_bytes)
    return _process_and_store_resume(
        db=db,
        student=current_student,
        filename=filename,
        text=text,
        stored_path=str(stored_path),
        file_size_bytes=len(raw_bytes),
    )


@router.post("/analyze-text")
def analyze_pasted_resume_text(
    payload: ResumeTextFallbackRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    return _process_and_store_resume(
        db=db,
        student=current_student,
        filename=payload.filename,
        text=payload.text.strip(),
        stored_path="",
        file_size_bytes=len(payload.text.encode("utf-8")),
    )


def _sections_with_breakdown(record: ResumeRecord, extracted: list) -> dict:
    sections = json.loads(record.parsed_sections_json or "{}")
    if "ats_breakdown" not in sections:  # records created before the breakdown existed
        sections["ats_breakdown"] = ats_breakdown(record.extracted_text or "", extracted)
    return sections


@router.get("")
def list_resumes(
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    rows = (
        db.query(ResumeRecord)
        .filter(ResumeRecord.student_id == current_student.id)
        .order_by(ResumeRecord.created_at.desc())
        .all()
    )
    out = []
    for r in rows:
        skill_rows = (
            db.query(ExtractedResumeSkill)
            .filter(ExtractedResumeSkill.resume_id == r.id)
            .all()
        )
        extracted = loads_list(r.extracted_skills_json)
        gap_analysis = analyze_resume_skill_gaps(
            extracted, loads_list(current_student.skills_json), current_student.career_goal
        )
        out.append(
            {
                "id": r.id,
                "filename": r.filename,
                "file_size_bytes": r.file_size_bytes,
                "processing_status": r.processing_status,
                "ats_score": r.ats_score,
                "feedback": loads_list(r.ats_feedback_json),
                "extracted_skills": extracted,
                "review_skills": [
                    {
                        "id": sr.id,
                        "skill_name": sr.skill_name,
                        "category": sr.category,
                        "context_snippet": sr.context_snippet,
                        "status": sr.status,
                    }
                    for sr in skill_rows
                ],
                "parsed_sections": _sections_with_breakdown(r, extracted),
                "skill_gaps": gap_analysis,
                "text_preview": (r.extracted_text or "")[:500],
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
        )
    return {"resumes": out}


@router.post("/{resume_id}/reprocess")
def reprocess_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    record = (
        db.query(ResumeRecord)
        .filter(ResumeRecord.id == resume_id, ResumeRecord.student_id == current_student.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Resume record not found")

    text = record.extracted_text
    if record.stored_path and Path(record.stored_path).exists():
        text, _ = extract_text_from_pdf(Path(record.stored_path).read_bytes())

    extracted_skills = extract_skills_nlp(text)
    sections = extract_resume_sections(text, extracted_skills)
    breakdown = ats_breakdown(text, extracted_skills)
    ats_score = breakdown["total"]
    feedback = [c["tip"] for c in breakdown["components"].values() if c["tip"]] + breakdown["notes"]
    sections["ats_breakdown"] = breakdown

    record.extracted_text = text[:12000]
    record.extracted_skills_json = json.dumps(extracted_skills)
    record.parsed_sections_json = json.dumps(sections)
    record.ats_feedback_json = json.dumps(feedback)
    record.ats_score = ats_score
    record.processing_status = "needs_review"

    previous = {
        r.skill_name: r.status
        for r in db.query(ExtractedResumeSkill).filter(ExtractedResumeSkill.resume_id == record.id).all()
    }
    db.query(ExtractedResumeSkill).filter(ExtractedResumeSkill.resume_id == record.id).delete()
    for item in sections.get("skill_details", []):
        db.add(
            ExtractedResumeSkill(
                resume_id=record.id,
                student_id=current_student.id,
                skill_name=item["skill_name"],
                category=item["category"],
                context_snippet=item["context_snippet"],
                status=previous.get(item["skill_name"], "pending_review"),  # keep earlier decisions
            )
        )

    db.commit()
    return {"message": "Resume reprocessed", "resume_id": record.id, "extracted_skills": extracted_skills, "ats_score": ats_score}


@router.post("/{resume_id}/confirm-skills")
def confirm_resume_skills(
    resume_id: int,
    payload: ResumeSkillReviewRequest,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    record = (
        db.query(ResumeRecord)
        .filter(ResumeRecord.id == resume_id, ResumeRecord.student_id == current_student.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Resume record not found")

    confirmed_set = {s.strip() for s in payload.confirmed_skills if s.strip()}
    rejected_set = {s.strip() for s in payload.rejected_skills if s.strip()}
    custom_clean = dedupe_canonical([s for s in payload.custom_skills if s.strip()])

    rows = db.query(ExtractedResumeSkill).filter(ExtractedResumeSkill.resume_id == record.id).all()
    for row in rows:
        if row.skill_name in confirmed_set:
            row.status = "confirmed"
        elif row.skill_name in rejected_set:
            row.status = "rejected"

    to_merge = list(confirmed_set | set(custom_clean))
    for skill in to_merge:
        upsert_student_skill(
            db,
            current_student,
            skill_name=skill,
            source_type="resume_extracted",
            source_ref=f"Resume: {record.filename}",
            evidence_detail="Confirmed by student from resume extraction (unverified until assessed).",
            proficiency_signal=28.0,
        )

    record.processing_status = "confirmed"
    sync_student_skill_list(db, current_student)
    recompute_readiness(db, current_student)
    db.commit()

    return {
        "message": f"Confirmed {len(to_merge)} resume-extracted skills into Central Student Skill Profile.",
        "confirmed_skills": sorted(to_merge),
        "merged_profile_skills": loads_list(current_student.skills_json),
        "readiness_score": current_student.readiness_score,
    }


@router.delete("/{resume_id}")
def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_student: Student = Depends(get_current_student),
):
    record = (
        db.query(ResumeRecord)
        .filter(ResumeRecord.id == resume_id, ResumeRecord.student_id == current_student.id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="Resume record not found")

    if record.stored_path:
        path = Path(record.stored_path)
        if path.exists() and path.is_file():
            try:
                path.unlink()
            except Exception:
                pass

    db.delete(record)
    db.flush()
    recompute_readiness(db, current_student)
    db.commit()
    return {"message": "Resume deleted securely."}
