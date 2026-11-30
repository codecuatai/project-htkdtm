"""Idempotent seed for SmartEdu internal courses and Udemy crawl batch."""

from __future__ import annotations

import asyncio
import logging

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.category import Category
from app.models.course import Course
from app.models.course_content import Lesson, Section
from app.models.smartedu import CrawlBatch
from app.models.user import User
from app.services.taxonomy_service import (
    load_internal_courses_seed,
    load_udemy_csv_summary,
)

logger = logging.getLogger(__name__)


async def seed_smartedu_data(db: AsyncSession) -> dict[str, int]:
    """Ensure SmartEdu has published internal courses and a real crawl batch if empty."""
    created_courses = 0
    created_batches = 0

    pub_count = (
        await db.execute(select(func.count(Course.id)).where(Course.status == "published"))
    ).scalar() or 0

    if pub_count == 0:
        # Ensure a default lecturer account owns seeded courses
        lecturer_res = await db.execute(
            select(User).where(User.role == "lecturer").limit(1)
        )
        lecturer = lecturer_res.scalar_one_or_none()
        if lecturer is None:
            lecturer = User(
                email="lecturer.seed@learninghubs.tech",
                password_hash=hash_password("SeedLecturer@2026!"),
                full_name="Giảng viên SmartEdu",
                role="lecturer",
                is_active=True,
            )
            db.add(lecturer)
            await db.flush()

        cat_res = await db.execute(select(Category).limit(1))
        default_cat = cat_res.scalar_one_or_none()

        seed_items = load_internal_courses_seed()
        for item in seed_items:
            title = (item.get("title") or "").strip()
            if not title:
                continue
            existing = (
                await db.execute(select(Course).where(Course.title == title))
            ).scalar_one_or_none()
            if existing is not None:
                continue

            skills = item.get("skills") or []
            course = Course(
                lecturer_id=lecturer.id,
                category_id=default_cat.id if default_cat else None,
                title=title,
                description=item.get("description") or f"Khóa học nội bộ SmartEdu: {title}",
                price_vnd=int(item.get("price_amount") or 0),
                status="published",
                level=str(item.get("level") or "BEGINNER").upper(),
                language=str(item.get("language") or "vi")[:10],
                tags=", ".join(skills) if isinstance(skills, list) else str(skills),
                learning_outcomes=", ".join(skills) if isinstance(skills, list) else None,
            )
            db.add(course)
            await db.flush()

            section = Section(
                course_id=course.id,
                title="Chương 1: Kiến thức nền tảng & Thực hành",
                order_index=1,
            )
            db.add(section)
            await db.flush()

            lesson = Lesson(
                section_id=section.id,
                title=f"Bài 1: Tổng quan {title}",
                content=course.description,
                order_index=1,
                duration_minutes=max(15, int(item.get("duration_minutes") or 30) // 4),
            )
            db.add(lesson)
            created_courses += 1

    batch_count = (await db.execute(select(func.count(CrawlBatch.id)))).scalar() or 0
    if batch_count == 0:
        summary = load_udemy_csv_summary(sample_limit=10)
        if summary["total"] > 0:
            batch = CrawlBatch(
                batch_code="BATCH-UDEMY-2026-11",
                source_name="Udemy Public Metadata (data/datasets/udemy_courses.csv)",
                status="reviewed",
                total_records=summary["total"],
                clean_records=summary["clean"],
                flagged_records=summary["flagged"],
                reviewed_by="Pipeline Kiểm định SmartEdu",
                records_json=summary["samples"],
            )
            db.add(batch)
            created_batches += 1

    if created_courses > 0 or created_batches > 0:
        await db.commit()
    return {"created_courses": created_courses, "created_batches": created_batches}


async def _main() -> None:
    async with AsyncSessionLocal() as db:
        result = await seed_smartedu_data(db)
        print("SmartEdu seed complete:", result)


if __name__ == "__main__":
    asyncio.run(_main())
