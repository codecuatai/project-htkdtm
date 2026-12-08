from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.dependencies.auth import ensure_owner_or_admin, require_admin, require_roles
from app.dependencies.db import get_db
from app.models.course import Course
from app.models.course_content import Lesson, Section
from app.models.smartedu import CourseReviewLog, CrawlBatch
from app.models.user import User
from app.scripts.seed_smartedu_courses import seed_smartedu_data
from app.services.audit_service import extract_client_ip, log_audit_event

router = APIRouter()


class SubmitReviewRequest(BaseModel):
    note: str | None = Field(default=None, max_length=1000)


class RejectCourseRequest(BaseModel):
    reason: str = Field(..., min_length=3, max_length=1000)


@router.post("/courses/{course_id}/submit-review")
async def submit_course_for_review(
    request: Request,
    course_id: UUID,
    payload: SubmitReviewRequest | None = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("lecturer", "admin")),
) -> dict[str, Any]:
    course = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy khóa học.")
    ensure_owner_or_admin(
        current_user,
        course.lecturer_id,
        detail="Không có quyền gửi duyệt khóa học này.",
    )

    before_state = {"status": course.status, "approval_status": course.approval_status}
    course.status = "pending_review"
    course.approval_status = "pending_review"
    log = CourseReviewLog(
        course_id=course.id,
        action="submit_review",
        reviewer_id=current_user.id,
        reviewer_name=current_user.full_name or current_user.email,
        reason=payload.note if payload else None,
    )
    db.add(log)
    log_audit_event(
        db,
        actor_id=current_user.id,
        actor_role=current_user.role,
        action="course.submit_review",
        target_type="course",
        target_id=course.id,
        before_state=before_state,
        after_state={"status": course.status, "approval_status": course.approval_status},
        reason=payload.note if payload else None,
        ip_address=extract_client_ip(request),
    )
    await db.commit()
    return {"id": str(course.id), "status": course.status}


@router.get("/admin/courses/approvals")
async def list_course_approvals(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict[str, Any]:
    courses_res = await db.execute(
        select(Course)
        .options(selectinload(Course.lecturer))
        .order_by(Course.updated_at.desc())
    )
    courses = list(courses_res.scalars().all())
    if not courses:
        await seed_smartedu_data(db)
        courses_res = await db.execute(
            select(Course)
            .options(selectinload(Course.lecturer))
            .order_by(Course.updated_at.desc())
        )
        courses = list(courses_res.scalars().all())

    # Count sections & lessons per course
    sec_rows = (
        await db.execute(select(Section.course_id, func.count(Section.id)).group_by(Section.course_id))
    ).all()
    section_counts = {cid: int(cnt) for cid, cnt in sec_rows}

    les_rows = (
        await db.execute(
            select(Section.course_id, func.count(Lesson.id))
            .join(Lesson, Lesson.section_id == Section.id)
            .group_by(Section.course_id)
        )
    ).all()
    lesson_counts = {cid: int(cnt) for cid, cnt in les_rows}

    logs_res = await db.execute(select(CourseReviewLog).order_by(CourseReviewLog.created_at.desc()))
    latest_log_by_course: dict[UUID, CourseReviewLog] = {}
    for lg in logs_res.scalars().all():
        if lg.course_id not in latest_log_by_course:
            latest_log_by_course[lg.course_id] = lg

    items: list[dict[str, Any]] = []
    for c in courses:
        raw_status = (c.status or "draft").lower()
        mapped_status = (
            raw_status
            if raw_status in {"pending_review", "published", "rejected"}
            else "pending_review"
        )
        lg = latest_log_by_course.get(c.id)
        skills = [t.strip() for t in (c.tags or "").split(",") if t.strip()]
        items.append(
            {
                "id": str(c.id),
                "title": c.title,
                "description": c.description or "",
                "lecturer_name": (c.lecturer.full_name or c.lecturer.email) if c.lecturer else "Giảng viên",
                "price": int(c.price_vnd or 0),
                "level": (c.level or "BEGINNER").lower(),
                "status": mapped_status,
                "skills": skills,
                "sections_count": section_counts.get(c.id, 0),
                "lessons_count": lesson_counts.get(c.id, 0),
                "submitted_at": c.created_at.isoformat() if c.created_at else None,
                "reviewed_by": lg.reviewer_name if lg and lg.action in {"approve", "reject"} else None,
                "reviewed_at": lg.created_at.isoformat() if lg and lg.action in {"approve", "reject"} else None,
                "rejection_reason": lg.reason if lg and lg.action == "reject" else None,
            }
        )

    return {"items": items, "total": len(items)}


@router.post("/admin/courses/{course_id}/approve")
async def approve_course(
    request: Request,
    course_id: UUID,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(require_admin),
) -> dict[str, Any]:
    course = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy khóa học.")

    before_state = {"status": course.status, "approval_status": course.approval_status}
    course.status = "published"
    course.approval_status = "approved"
    log = CourseReviewLog(
        course_id=course.id,
        action="approve",
        reviewer_id=admin_user.id,
        reviewer_name=admin_user.full_name or admin_user.email,
        reason=None,
    )
    db.add(log)
    log_audit_event(
        db,
        actor_id=admin_user.id,
        actor_role=admin_user.role,
        action="course.approve",
        target_type="course",
        target_id=course.id,
        before_state=before_state,
        after_state={"status": course.status, "approval_status": course.approval_status},
        ip_address=extract_client_ip(request),
    )
    await db.commit()
    return {
        "id": str(course.id),
        "status": "published",
        "reviewed_by": log.reviewer_name,
        "reviewed_at": log.created_at.isoformat(),
    }


@router.post("/admin/courses/{course_id}/reject")
async def reject_course(
    request: Request,
    course_id: UUID,
    payload: RejectCourseRequest,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(require_admin),
) -> dict[str, Any]:
    course = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy khóa học.")

    before_state = {"status": course.status, "approval_status": course.approval_status}
    course.status = "rejected"
    course.approval_status = "rejected"
    log = CourseReviewLog(
        course_id=course.id,
        action="reject",
        reviewer_id=admin_user.id,
        reviewer_name=admin_user.full_name or admin_user.email,
        reason=payload.reason.strip(),
    )
    db.add(log)
    log_audit_event(
        db,
        actor_id=admin_user.id,
        actor_role=admin_user.role,
        action="course.reject",
        target_type="course",
        target_id=course.id,
        before_state=before_state,
        after_state={"status": course.status, "approval_status": course.approval_status},
        reason=payload.reason.strip(),
        ip_address=extract_client_ip(request),
    )
    await db.commit()
    return {
        "id": str(course.id),
        "status": "rejected",
        "reviewed_by": log.reviewer_name,
        "reviewed_at": log.created_at.isoformat(),
        "rejection_reason": log.reason,
    }


def _serialize_batch(batch: CrawlBatch) -> dict[str, Any]:
    return {
        "id": batch.batch_code,
        "source_name": batch.source_name,
        "crawled_at": batch.crawled_at.isoformat() if batch.crawled_at else None,
        "total_records": batch.total_records,
        "clean_records": batch.clean_records,
        "flagged_records": batch.flagged_records,
        "status": batch.status,
        "dataset_version": batch.dataset_version,
        "reviewed_by": batch.reviewed_by,
        "published_by": batch.published_by,
        "published_at": batch.published_at.isoformat() if batch.published_at else None,
        "records": list(batch.records_json or []),
    }


@router.get("/admin/crawl-batches")
async def list_crawl_batches(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
) -> dict[str, Any]:
    res = await db.execute(select(CrawlBatch).order_by(CrawlBatch.created_at.desc()))
    batches = list(res.scalars().all())
    if not batches:
        await seed_smartedu_data(db)
        res = await db.execute(select(CrawlBatch).order_by(CrawlBatch.created_at.desc()))
        batches = list(res.scalars().all())
    return {"items": [_serialize_batch(b) for b in batches]}


@router.post("/admin/crawl-batches/{batch_code}/review")
async def review_crawl_batch(
    request: Request,
    batch_code: str,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(require_admin),
) -> dict[str, Any]:
    batch = (
        await db.execute(select(CrawlBatch).where(CrawlBatch.batch_code == batch_code))
    ).scalar_one_or_none()
    if batch is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy batch crawl.")

    before_state = {"status": batch.status, "reviewed_by": batch.reviewed_by}
    if batch.status == "staging":
        batch.status = "reviewed"
    batch.reviewed_by = admin_user.full_name or admin_user.email
    log_audit_event(
        db,
        actor_id=admin_user.id,
        actor_role=admin_user.role,
        action="crawl_batch.review",
        target_type="crawl_batch",
        target_id=batch.batch_code,
        before_state=before_state,
        after_state={"status": batch.status, "reviewed_by": batch.reviewed_by},
        ip_address=extract_client_ip(request),
    )
    await db.commit()
    await db.refresh(batch)
    return _serialize_batch(batch)


@router.post("/admin/crawl-batches/{batch_code}/publish")
async def publish_crawl_batch(
    request: Request,
    batch_code: str,
    db: AsyncSession = Depends(get_db),
    admin_user: User = Depends(require_admin),
) -> dict[str, Any]:
    batch = (
        await db.execute(select(CrawlBatch).where(CrawlBatch.batch_code == batch_code))
    ).scalar_one_or_none()
    if batch is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy batch crawl.")

    before_state = {
        "status": batch.status,
        "dataset_version": batch.dataset_version,
        "published_by": batch.published_by,
    }
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    version = f"v{now.strftime('%Y.%m.%d')}-{batch.batch_code[-2:]}"
    batch.status = "published"
    batch.dataset_version = version
    batch.published_by = admin_user.full_name or admin_user.email
    batch.published_at = now
    if not batch.reviewed_by:
        batch.reviewed_by = batch.published_by
    log_audit_event(
        db,
        actor_id=admin_user.id,
        actor_role=admin_user.role,
        action="crawl_batch.publish",
        target_type="crawl_batch",
        target_id=batch.batch_code,
        before_state=before_state,
        after_state={
            "status": batch.status,
            "dataset_version": batch.dataset_version,
            "published_by": batch.published_by,
        },
        ip_address=extract_client_ip(request),
    )
    await db.commit()
    await db.refresh(batch)
    return _serialize_batch(batch)
