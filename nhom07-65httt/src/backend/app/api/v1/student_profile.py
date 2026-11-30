from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_user
from app.dependencies.db import get_db
from app.models.smartedu import StudentLearningProfile
from app.models.user import User
from app.services.taxonomy_service import (
    evaluate_intake_submission,
    load_intake_questions_data,
)

router = APIRouter()


class StudentProfileUpdate(BaseModel):
    career_goal: str | None = Field(default=None, max_length=255)
    skills: list[str] = Field(default_factory=list)
    level: str = Field(default="beginner", max_length=50)
    max_budget: int | None = Field(default=None, ge=0)
    hours_per_week: int | None = Field(default=None, ge=0, le=168)


class IntakeSubmitRequest(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict)


def _serialize_profile(profile: StudentLearningProfile | None) -> dict[str, Any]:
    if profile is None:
        return {
            "career_goal": "",
            "skills": [],
            "level": "beginner",
            "max_budget": None,
            "hours_per_week": None,
            "intake_result": None,
            "updated_at": None,
        }
    return {
        "career_goal": profile.career_goal or "",
        "skills": list(profile.skills_json or []),
        "level": profile.level or "beginner",
        "max_budget": profile.max_budget,
        "hours_per_week": profile.hours_per_week,
        "intake_result": profile.intake_result_json,
        "updated_at": profile.updated_at.isoformat() if profile.updated_at else None,
    }


@router.get("/student/profile")
async def get_student_profile(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    res = await db.execute(
        select(StudentLearningProfile).where(StudentLearningProfile.user_id == current_user.id)
    )
    profile = res.scalar_one_or_none()
    return _serialize_profile(profile)


@router.put("/student/profile")
async def upsert_student_profile(
    payload: StudentProfileUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    res = await db.execute(
        select(StudentLearningProfile).where(StudentLearningProfile.user_id == current_user.id)
    )
    profile = res.scalar_one_or_none()
    cleaned_skills = [s.strip() for s in payload.skills if s and s.strip()]

    if profile is None:
        profile = StudentLearningProfile(
            user_id=current_user.id,
            career_goal=(payload.career_goal or "").strip() or None,
            skills_json=cleaned_skills,
            level=payload.level.strip().lower() or "beginner",
            max_budget=payload.max_budget,
            hours_per_week=payload.hours_per_week,
        )
        db.add(profile)
    else:
        profile.career_goal = (payload.career_goal or "").strip() or None
        profile.skills_json = cleaned_skills
        profile.level = payload.level.strip().lower() or "beginner"
        profile.max_budget = payload.max_budget
        profile.hours_per_week = payload.hours_per_week
        profile.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    await db.commit()
    await db.refresh(profile)
    return _serialize_profile(profile)


@router.get("/intake/questions")
async def get_intake_questions(
    _: User = Depends(get_current_user),
) -> dict[str, Any]:
    data = load_intake_questions_data()
    public_questions = [
        {
            "question_id": q["question_id"],
            "skill_id": q["skill_id"],
            "difficulty": q["difficulty"],
            "prompt": q["prompt"],
            "options": q["options"],
            "estimated_seconds": q.get("estimated_seconds", 15),
        }
        for q in data.get("questions", [])
        if q.get("is_active", True)
    ]
    return {
        "title": data.get("title", "SmartEdu Intake Test"),
        "description": data.get("description", ""),
        "estimated_duration_minutes": data.get("estimated_duration_minutes", 5),
        "total": len(public_questions),
        "questions": public_questions,
    }


@router.post("/intake/submit")
async def submit_intake_test(
    payload: IntakeSubmitRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    evaluation = evaluate_intake_submission(payload.answers)
    completed_at = datetime.now(timezone.utc).isoformat()
    result_record = {
        **evaluation,
        "completedAt": completed_at,
    }

    res = await db.execute(
        select(StudentLearningProfile).where(StudentLearningProfile.user_id == current_user.id)
    )
    profile = res.scalar_one_or_none()
    if profile is None:
        profile = StudentLearningProfile(
            user_id=current_user.id,
            career_goal=evaluation["recommended_track"],
            skills_json=evaluation["achieved_skill_names"],
            level=evaluation["level_code"],
            intake_result_json=result_record,
        )
        db.add(profile)
    else:
        existing_skills = list(profile.skills_json or [])
        merged = list(dict.fromkeys([*existing_skills, *evaluation["achieved_skill_names"]]))
        profile.skills_json = merged
        profile.level = evaluation["level_code"]
        if not profile.career_goal:
            profile.career_goal = evaluation["recommended_track"]
        profile.intake_result_json = result_record
        profile.updated_at = datetime.now(timezone.utc).replace(tzinfo=None)

    await db.commit()
    return result_record
