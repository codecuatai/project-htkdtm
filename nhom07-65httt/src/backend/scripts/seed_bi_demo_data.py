"""Seed rich, realistic 90-day local BI demo dataset for Learning Hub & Apache Superset (D1/D2/D3).

Populates OLTP tables (`users`, `quotas`, `student_learning_profiles`, `orders`, `order_items`,
`payments`, `refunds`, `enrollments`, `lesson_progress`, `quiz_attempts`, `assignment_submissions`,
`reviews`, `learning_events`, `recommendation_runs`, `recommendation_items`, `model_evaluations`)
and complements the `analytics.*` star schema (`dim_skill`, `bridge_course_skill`,
`fact_course_view_event`, `fact_cash_transaction` refunds, `fact_recommendation_event` clicks,
`fact_model_evaluation`) while keeping full compatibility with `worker`'s `analytics_batch.py` ETL.

Intended for LOCAL demo/BI visualization only. Idempotent by deterministic emails/keys.
"""

from __future__ import annotations

import asyncio
import calendar
import hashlib
import random
import sys
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import func, select, text

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.core.database import async_session_factory  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.models.category import Category  # noqa: E402
from app.models.commerce import Order, OrderItem, Refund  # noqa: E402
from app.models.course import Course  # noqa: E402
from app.models.course_content import (  # noqa: E402
    Assignment,
    AssignmentSubmission,
    Lesson,
    Quiz,
    QuizAttempt,
    Review,
    Section,
)
from app.models.enrollment import Enrollment  # noqa: E402
from app.models.lesson_progress import LessonProgress  # noqa: E402
from app.models.model_evaluation import ModelEvaluation  # noqa: E402
from app.models.payment import Payment  # noqa: E402
from app.models.quota import Quota  # noqa: E402
from app.models.recommendation import RecommendationItem, RecommendationRun  # noqa: E402
from app.models.smartedu import LearningEvent, StudentLearningProfile  # noqa: E402
from app.models.user import User  # noqa: E402

ENV_LABEL = "SANDBOX"
DATASET_VERSION = "v2026.12-bi-local"

VN_LAST_NAMES = [
    "Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ",
    "Võ", "Đặng", "Bùi", "Đỗ", "Hồ", "Ngô", "Dương", "Lý",
]
VN_MIDDLE_NAMES = [
    "Văn", "Thị", "Minh", "Hoàng", "Quốc", "Anh", "Ngọc", "Thanh",
    "Đức", "Hải", "Phương", "Gia", "Khánh", "Thảo", "Tuấn", "Hồng",
]
VN_FIRST_NAMES = [
    "An", "Bình", "Chi", "Dũng", "Duy", "Giang", "Hà", "Hải", "Hạnh", "Hiếu",
    "Hòa", "Hùng", "Huy", "Khánh", "Khoa", "Lan", "Linh", "Long", "Mai", "Nam",
    "Nga", "Ngân", "Nghĩa", "Nhung", "Phong", "Phúc", "Quân", "Quỳnh", "Sơn", "Tâm",
    "Thảo", "Thành", "Thịnh", "Trang", "Trinh", "Trung", "Tú", "Tuấn", "Vân", "Việt",
]

LECTURER_PROFILES = [
    ("bi.lecturer01@learninghubs.local", "TS. Nguyễn Minh Quân"),
    ("bi.lecturer02@learninghubs.local", "ThS. Trần Thu Hà"),
    ("bi.lecturer03@learninghubs.local", "KS. Lê Hoàng Long"),
    ("bi.lecturer04@learninghubs.local", "ThS. Phạm Ngọc Anh"),
    ("bi.lecturer05@learninghubs.local", "TS. Vũ Đình Khoa"),
    ("bi.lecturer06@learninghubs.local", "ThS. Đặng Phương Linh"),
]

CAREER_GOALS = [
    ("Backend Engineer", ["Python", "SQL", "FastAPI", "Docker", "PostgreSQL"], "Lập trình"),
    ("Fullstack Developer", ["HTML5", "CSS3", "TypeScript", "React", "Next.js", "Node.js"], "Lập trình"),
    ("AI & Data Engineer", ["Python", "Pandas", "Machine Learning", "PySpark", "LLM", "SQL"], "Trí tuệ nhân tạo"),
    ("Cloud & DevOps Engineer", ["Linux", "Docker", "Kubernetes", "AWS", "Terraform", "CI/CD"], "Lập trình"),
    ("UI/UX & Product Designer", ["Figma", "Design System", "Typography", "Color Theory", "Wireframing"], "Thiết kế"),
    ("Digital Growth Marketer", ["SEO", "Content Marketing", "Copywriting", "Analytics", "Storytelling"], "Marketing"),
    ("Product Manager & Scrum", ["Agile", "Scrum", "Product Strategy", "Startup", "Analytics"], "Kinh doanh"),
    ("Financial Analyst", ["Personal Finance", "Accounting", "Financial Statements", "DCF Valuation"], "Tài chính"),
    ("Global Communicator (IELTS)", ["IELTS", "Business English", "Presentation", "Negotiation"], "Ngôn ngữ"),
    ("Productivity & Leadership", ["Time Management", "Critical Thinking", "Negotiation", "Communication"], "Kỹ năng mềm"),
]

REVIEW_COMMENTS = {
    5: [
        "Khóa học rất chi tiết, video bài giảng dễ hiểu kết hợp tài liệu tiếng Việt chuẩn xác, áp dụng ngay vào đồ án.",
        "Nội dung bài bản từ nền tảng đến thực chiến. Bài Quiz và bài tập cuối khóa giúp củng cố kiến thức rất tốt.",
        "Giảng giải trực quan, bố cục chương mạch lạc, có mindmap ôn tập nhanh cực kỳ tiện lợi.",
        "Rất đáng học! Mình đã tự làm được dự án nhỏ hoàn chỉnh ngay sau khi hoàn thành khóa này.",
        "Chất lượng bài giảng vượt mong đợi, phần thực hành sát với yêu cầu phỏng vấn thực tế.",
    ],
    4: [
        "Nội dung rất tốt và thực tế, nếu bổ sung thêm ví dụ nâng cao nữa sẽ hoàn hảo 10/10.",
        "Lộ trình hợp lý, dễ theo dõi. Mình đặc biệt thích phần bài tập thực hành cuối khóa.",
        "Video sắc nét, tài liệu tóm tắt dễ nhớ, phù hợp tự học cuối tuần.",
    ],
    3: [
        "Kiến thức nền tảng ổn, một số đoạn video tiếng Anh hơi nhanh nên cần đọc kỹ phần tóm tắt tiếng Việt.",
    ],
}

REFUND_REASONS = [
    "Đăng ký nhầm khóa học khác chuyên ngành",
    "Thay đổi kế hoạch học tập học kỳ này",
    "Muốn chuyển sang khóa nâng cao hơn cùng danh mục",
]

PAYMENT_METHODS = ["vnpay", "momo", "bank_transfer", "zalopay"]
PAYMENT_WEIGHTS = [0.42, 0.31, 0.17, 0.10]


def _utcnow_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _date_dim_row(d: date) -> dict[str, Any]:
    return {
        "date_key": int(d.strftime("%Y%m%d")),
        "calendar_date": d,
        "day_of_month": d.day,
        "day_of_week": d.isoweekday(),
        "day_name": d.strftime("%A"),
        "day_of_year": d.timetuple().tm_yday,
        "week_of_year": d.isocalendar().week,
        "month_number": d.month,
        "month_name": d.strftime("%B"),
        "quarter_number": (d.month - 1) // 3 + 1,
        "year_number": d.year,
        "is_weekend": d.isoweekday() >= 6,
        "is_month_end": d.day == calendar.monthrange(d.year, d.month)[1],
    }


def _weighted_day_offset(rng: random.Random, max_days: int = 74, min_days: int = 1) -> int:
    """Return days-ago with realistic growth curve (more recent activity) + mature cohorts."""
    r = rng.random()
    if r < 0.42:
        # Mature 30d+ cohort (days 31..max_days) so 30-day completion metrics are rich
        return rng.randint(31, max_days)
    if r < 0.78:
        # Mid window (days 8..30) so 7-day conversion cohorts are mature
        return rng.randint(8, 30)
    # Recent week (days min_days..7) for fresh momentum
    return rng.randint(min_days, 7)


async def seed_oltp_bi_data() -> dict[str, int]:
    rng = random.Random(20261217)
    now = _utcnow_naive()
    student_pw_hash = hash_password("Student123!")
    lecturer_pw_hash = hash_password("Lecturer123!")

    stats: dict[str, int] = {
        "students_created": 0,
        "lecturers_created": 0,
        "enrollments_created": 0,
        "orders_created": 0,
        "payments_created": 0,
        "refunds_created": 0,
        "lesson_progress_created": 0,
        "quiz_attempts_created": 0,
        "submissions_created": 0,
        "reviews_created": 0,
        "learning_events_created": 0,
        "rec_runs_created": 0,
        "rec_items_created": 0,
        "model_evals_created": 0,
    }

    async with async_session_factory() as db:
        # 1. Load categories, courses, sections, lessons, quizzes, assignments
        categories = (await db.execute(select(Category))).scalars().all()
        cat_by_id = {c.id: c for c in categories}
        courses = (
            await db.execute(
                select(Course).where(Course.offer_type == "INTERNAL", Course.status == "published")
            )
        ).scalars().all()
        if not courses:
            raise RuntimeError("No published INTERNAL courses found. Run seed_real_courses.py first.")

        course_lessons: dict[uuid.UUID, list[Lesson]] = {c.id: [] for c in courses}
        sec_rows = (await db.execute(select(Section).order_by(Section.order_index))).scalars().all()
        sec_to_course = {s.id: s.course_id for s in sec_rows}
        lesson_rows = (await db.execute(select(Lesson).order_by(Lesson.order_index))).scalars().all()
        for les in lesson_rows:
            cid = sec_to_course.get(les.section_id)
            if cid in course_lessons:
                course_lessons[cid].append(les)

        quiz_rows = (await db.execute(select(Quiz))).scalars().all()
        lesson_to_course = {les.id: sec_to_course.get(les.section_id) for les in lesson_rows}
        course_quiz: dict[uuid.UUID, Quiz] = {}
        for q in quiz_rows:
            cid = lesson_to_course.get(q.lesson_id)
            if cid and cid not in course_quiz:
                course_quiz[cid] = q

        assign_rows = (await db.execute(select(Assignment))).scalars().all()
        course_assignment: dict[uuid.UUID, Assignment] = {}
        for a in assign_rows:
            cid = lesson_to_course.get(a.lesson_id)
            if cid and cid not in course_assignment:
                course_assignment[cid] = a

        # 2. Seed 6 lecturers
        existing_users = (await db.execute(select(User))).scalars().all()
        users_by_email = {u.email: u for u in existing_users}

        lecturers: list[User] = []
        for idx, (email, full_name) in enumerate(LECTURER_PROFILES):
            u = users_by_email.get(email)
            if not u:
                u = User(
                    id=uuid.uuid4(),
                    email=email,
                    password_hash=lecturer_pw_hash,
                    full_name=full_name,
                    role="lecturer",
                    is_active=True,
                    created_at=now - timedelta(days=95 - idx * 3),
                    updated_at=now,
                )
                db.add(u)
                db.add(
                    Quota(
                        id=uuid.uuid4(),
                        user_id=u.id,
                        storage_limit_mb=20480,
                        storage_used_mb=rng.randint(150, 900),
                        video_limit=100,
                        video_used=rng.randint(5, 18),
                        token_limit=3000000,
                        token_used=rng.randint(50000, 350000),
                    )
                )
                users_by_email[email] = u
                stats["lecturers_created"] += 1
            lecturers.append(u)

        # Distribute some courses across our lecturers for realistic Lecturer Analytics too
        for idx, course in enumerate(courses):
            if idx >= 6:  # keep first 6 courses on existing e2e_lecturer for QA continuity
                course.lecturer_id = lecturers[idx % len(lecturers)].id

        # 3. Seed 80 realistic Vietnamese student accounts + learning profiles
        students: list[User] = []
        student_goal_cat: dict[uuid.UUID, str] = {}
        existing_profiles = {
            p.user_id
            for p in (await db.execute(select(StudentLearningProfile))).scalars().all()
        }

        for i in range(1, 81):
            email = f"bi.student{i:02d}@learninghubs.local"
            goal_name, goal_skills, pref_cat = CAREER_GOALS[(i - 1) % len(CAREER_GOALS)]
            u = users_by_email.get(email)
            if not u:
                full_name = (
                    f"{VN_LAST_NAMES[(i * 3) % len(VN_LAST_NAMES)]} "
                    f"{VN_MIDDLE_NAMES[(i * 5) % len(VN_MIDDLE_NAMES)]} "
                    f"{VN_FIRST_NAMES[(i * 7) % len(VN_FIRST_NAMES)]}"
                )
                reg_days_ago = max(3, int(90 - (i / 80.0) * 84) + rng.randint(-2, 2))
                u = User(
                    id=uuid.uuid4(),
                    email=email,
                    password_hash=student_pw_hash,
                    full_name=full_name,
                    role="student",
                    is_active=True,
                    created_at=now - timedelta(days=min(92, max(2, reg_days_ago))),
                    updated_at=now,
                )
                db.add(u)
                db.add(
                    Quota(
                        id=uuid.uuid4(),
                        user_id=u.id,
                        storage_limit_mb=5120,
                        storage_used_mb=rng.randint(10, 400),
                        video_limit=20,
                        video_used=rng.randint(0, 6),
                        token_limit=1000000,
                        token_used=rng.randint(15000, 260000),
                    )
                )
                users_by_email[email] = u
                stats["students_created"] += 1

            students.append(u)
            student_goal_cat[u.id] = pref_cat

        await db.flush()

        for i, u in enumerate(students, start=1):
            goal_name, goal_skills, _pref_cat = CAREER_GOALS[(i - 1) % len(CAREER_GOALS)]
            if u.id not in existing_profiles:
                db.add(
                    StudentLearningProfile(
                        id=uuid.uuid4(),
                        user_id=u.id,
                        career_goal=goal_name,
                        skills_json=goal_skills[:3],
                        intake_skills_json=goal_skills,
                        level=rng.choice(["BEGINNER", "INTERMEDIATE", "ADVANCED"]),
                        max_budget=rng.choice([300000, 500000, 800000, 1200000]),
                        hours_per_week=rng.choice([4, 6, 8, 10, 12]),
                        confirmed_at=u.created_at + timedelta(hours=2),
                        created_at=u.created_at,
                        updated_at=now,
                    )
                )
                existing_profiles.add(u.id)

        await db.flush()

        # 4. Seed Enrollments, Orders, Payments, Refunds, LessonProgress, QuizAttempts, Submissions, Reviews
        existing_enr_pairs = {
            (e.student_id, e.course_id)
            for e in (await db.execute(select(Enrollment))).scalars().all()
        }

        courses_by_cat: dict[str, list[Course]] = {}
        for c in courses:
            cname = cat_by_id[c.category_id].name if c.category_id in cat_by_id else "Lập trình"
            courses_by_cat.setdefault(cname, []).append(c)

        created_paid_records: list[tuple[Payment, OrderItem, Course, User]] = []
        created_enrollments_meta: list[tuple[Enrollment, Course, User]] = []
        course_view_counter: dict[uuid.UUID, int] = {c.id: rng.randint(45, 160) for c in courses}

        # Ensure every single course gets healthy enrollment & transaction volume
        student_idx_cursor = 0
        target_enrollments_per_student = 3

        for s in students:
            pref_cat = student_goal_cat[s.id]
            pref_pool = courses_by_cat.get(pref_cat, [])
            chosen: list[Course] = []

            # Pick 1-2 courses from preferred category + 1-2 from other categories
            if pref_pool:
                chosen.extend(rng.sample(pref_pool, k=min(len(pref_pool), rng.randint(1, 2))))
            remaining = [c for c in courses if c not in chosen]
            extra_k = max(1, target_enrollments_per_student + rng.choice([0, 0, 1]) - len(chosen))
            chosen.extend(rng.sample(remaining, k=min(len(remaining), extra_k)))

            # Also ensure round-robin coverage for less-enrolled courses
            rr_course = courses[student_idx_cursor % len(courses)]
            student_idx_cursor += 1
            if rr_course not in chosen and rng.random() < 0.55:
                chosen.append(rr_course)

            for course in chosen:
                if (s.id, course.id) in existing_enr_pairs:
                    continue
                existing_enr_pairs.add((s.id, course.id))

                max_ago = max(2, min(74, (now - s.created_at).days))
                if max_ago >= 35:
                    days_ago = _weighted_day_offset(rng, max_days=max_ago, min_days=1)
                else:
                    days_ago = rng.randint(1, max_ago)
                enrolled_at = now - timedelta(
                    days=days_ago,
                    hours=rng.randint(0, 16),
                    minutes=rng.randint(0, 59),
                )

                # Decide completion: realistic ~62% completion rate for 30d+ cohorts, ~35% for younger cohorts
                is_mature = days_ago >= 31
                if is_mature:
                    completed = rng.random() < 0.64
                else:
                    completed = rng.random() < 0.34

                if completed:
                    # Most mature completions finish within 6..28 days (inside 30d cohort window!)
                    finish_span = rng.randint(5, min(28, max(5, days_ago - 1))) if days_ago > 6 else max(1, days_ago - 1)
                    completed_at: datetime | None = enrolled_at + timedelta(days=finish_span, hours=rng.randint(1, 10))
                    if completed_at > now:
                        completed_at = now - timedelta(hours=2)
                    enr_status = "completed"
                    progress_pct = 100
                else:
                    completed_at = None
                    enr_status = "active"
                    progress_pct = rng.choice([25, 40, 50, 60, 75])

                price = int(course.price_vnd or 0)
                method = rng.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS, k=1)[0] if price > 0 else "free"
                tx_id = f"BI-TX-{uuid.uuid4().hex[:14].upper()}"

                enr = Enrollment(
                    id=uuid.uuid4(),
                    student_id=s.id,
                    course_id=course.id,
                    payment_amount_vnd=price,
                    payment_status="completed",
                    payment_method=method,
                    transaction_id=tx_id,
                    status=enr_status,
                    progress_percent=progress_pct,
                    last_accessed_at=completed_at or (enrolled_at + timedelta(days=min(days_ago, rng.randint(1, 10)))),
                    enrolled_at=enrolled_at,
                    completed_at=completed_at,
                )
                db.add(enr)
                stats["enrollments_created"] += 1
                created_enrollments_meta.append((enr, course, s))
                course_view_counter[course.id] = course_view_counter.get(course.id, 50) + rng.randint(2, 5)

                # Create Order + OrderItem + Payment for paid courses
                if price > 0:
                    discount = rng.choice([0, 0, 0, 20000, 30000, 50000])
                    discount = min(discount, max(0, price - 50000))
                    final_price = price - discount
                    order = Order(
                        id=uuid.uuid4(),
                        order_code=f"LH-{enrolled_at.strftime('%y%m%d')}-{uuid.uuid4().hex[:6].upper()}",
                        user_id=s.id,
                        status="paid",
                        coupon_code="SMARTEDU2026" if discount > 0 else None,
                        subtotal_vnd=price,
                        discount_vnd=discount,
                        total_vnd=final_price,
                        currency="VND",
                        data_environment=ENV_LABEL,
                        created_at=enrolled_at - timedelta(minutes=rng.randint(3, 25)),
                        paid_at=enrolled_at,
                    )
                    db.add(order)
                    order_item = OrderItem(
                        id=uuid.uuid4(),
                        order_id=order.id,
                        course_id=course.id,
                        course_title_snapshot=course.title[:255],
                        unit_price_vnd=price,
                        discount_vnd=discount,
                        final_price_vnd=final_price,
                        created_at=order.created_at,
                    )
                    db.add(order_item)
                    payment = Payment(
                        id=uuid.uuid4(),
                        enrollment_id=enr.id,
                        order_id=order.id,
                        student_id=s.id,
                        course_id=course.id,
                        amount_vnd=final_price,
                        payment_method=method,
                        transaction_id=tx_id,
                        idempotency_key=f"idem-{tx_id}",
                        payment_status="completed",
                        paid_at=enrolled_at,
                        created_at=order.created_at,
                    )
                    db.add(payment)
                    stats["orders_created"] += 1
                    stats["payments_created"] += 1
                    created_paid_records.append((payment, order_item, course, s))

                # Seed LessonProgress
                lessons = course_lessons.get(course.id, [])
                if lessons:
                    n_done = len(lessons) if completed else max(1, int(round(len(lessons) * progress_pct / 100.0)))
                    for l_idx, les in enumerate(lessons[:n_done]):
                        done_at = enrolled_at + timedelta(days=l_idx + 1, hours=rng.randint(1, 8))
                        if completed_at and done_at > completed_at:
                            done_at = completed_at - timedelta(minutes=30 * (n_done - l_idx))
                        if done_at > now:
                            done_at = now - timedelta(hours=1)
                        db.add(
                            LessonProgress(
                                id=uuid.uuid4(),
                                enrollment_id=enr.id,
                                lesson_id=les.id,
                                completed=True,
                                completed_at=done_at,
                                created_at=done_at,
                                updated_at=done_at,
                            )
                        )
                        stats["lesson_progress_created"] += 1

                # Seed QuizAttempt (for all completed + ~65% of active enrollments)
                quiz = course_quiz.get(course.id)
                if quiz and (completed or rng.random() < 0.65):
                    score = rng.randint(75, 100) if completed else rng.randint(55, 95)
                    q_at = (completed_at - timedelta(hours=1)) if completed_at else (
                        enrolled_at + timedelta(days=min(days_ago, rng.randint(2, 12)))
                    )
                    if q_at > now:
                        q_at = now - timedelta(minutes=45)
                    db.add(
                        QuizAttempt(
                            id=uuid.uuid4(),
                            enrollment_id=enr.id,
                            quiz_id=quiz.id,
                            attempt_number=1,
                            score=score,
                            max_score=100,
                            passed=(score >= 70),
                            started_at=q_at - timedelta(minutes=rng.randint(6, 14)),
                            completed_at=q_at,
                        )
                    )
                    stats["quiz_attempts_created"] += 1

                # Seed AssignmentSubmission (~45% of enrollments)
                assign = course_assignment.get(course.id)
                if assign and (completed or rng.random() < 0.25):
                    sub_at = (completed_at - timedelta(hours=3)) if completed_at else (
                        enrolled_at + timedelta(days=min(days_ago, rng.randint(4, 15)))
                    )
                    if sub_at > now:
                        sub_at = now - timedelta(hours=2)
                    a_score = rng.randint(78, 98)
                    db.add(
                        AssignmentSubmission(
                            id=uuid.uuid4(),
                            assignment_id=assign.id,
                            student_id=s.id,
                            submission_text=(
                                f"Em đã hoàn thành đầy đủ yêu cầu thực hành cho khóa '{course.title[:60]}' "
                                "kèm mã nguồn, tài liệu mô tả và kết quả kiểm thử."
                            ),
                            score=a_score,
                            feedback="Bài làm chỉn chu, nắm vững kiến thức cốt lõi và trình bày rõ ràng.",
                            submitted_at=sub_at,
                            graded_at=sub_at + timedelta(hours=rng.randint(4, 24)),
                            is_late=False,
                        )
                    )
                    stats["submissions_created"] += 1

                # Seed Course Reviews (~55% of enrollments)
                if completed or rng.random() < 0.35:
                    rating = rng.choices([5, 4, 3], weights=[0.66, 0.27, 0.07], k=1)[0]
                    rev_at = (completed_at + timedelta(hours=rng.randint(2, 36))) if completed_at else (
                        enrolled_at + timedelta(days=min(days_ago, rng.randint(5, 14)))
                    )
                    if rev_at > now:
                        rev_at = now - timedelta(minutes=20)
                    db.add(
                        Review(
                            id=uuid.uuid4(),
                            enrollment_id=enr.id,
                            rating=rating,
                            comment=rng.choice(REVIEW_COMMENTS[rating]),
                            lecturer_reply="Cảm ơn bạn đã tham gia khóa học và gửi phản hồi tích cực!" if rating >= 4 and rng.random() < 0.5 else None,
                            replied_at=(rev_at + timedelta(hours=12)) if rating >= 4 and rng.random() < 0.5 else None,
                            created_at=rev_at,
                        )
                    )
                    stats["reviews_created"] += 1

                # Record LearningEvent (course_view 0-5 days prior + enroll)
                view_dt = enrolled_at - timedelta(days=rng.randint(0, 4), hours=rng.randint(1, 10))
                db.add(
                    LearningEvent(
                        id=uuid.uuid4(),
                        user_id=s.id,
                        event_type="course_view",
                        course_id=str(course.id),
                        duration_seconds=rng.randint(90, 480),
                        occurred_at=view_dt,
                    )
                )
                stats["learning_events_created"] += 1

        await db.flush()

        # 5. Seed ~14 approved Refunds (~6-7% of paid orders)
        existing_refund_count = (await db.execute(select(func.count(Refund.id)))).scalar() or 0
        if existing_refund_count < 10 and len(created_paid_records) >= 20:
            admin_user = (
                await db.execute(select(User).where(User.role == "admin").limit(1))
            ).scalar_one_or_none()
            refund_candidates = rng.sample(created_paid_records, k=min(14, max(8, len(created_paid_records) // 14)))
            for pay, oi, _course, stu in refund_candidates:
                ref_at = (pay.paid_at or now) + timedelta(days=rng.randint(1, 5))
                if ref_at > now:
                    ref_at = now - timedelta(hours=3)
                db.add(
                    Refund(
                        id=uuid.uuid4(),
                        payment_id=pay.id,
                        order_item_id=oi.id,
                        amount_vnd=pay.amount_vnd,
                        status="approved",
                        reason=rng.choice(REFUND_REASONS),
                        requested_by=stu.id,
                        processed_by=admin_user.id if admin_user else None,
                        created_at=ref_at - timedelta(hours=4),
                        processed_at=ref_at,
                    )
                )
                stats["refunds_created"] += 1

        # 6. Update courses.rating_avg, rating_count, view_count so catalog & admin dashboards sparkle
        rating_agg = (
            await db.execute(
                select(
                    Enrollment.course_id,
                    func.avg(Review.rating),
                    func.count(Review.id),
                )
                .join(Review, Review.enrollment_id == Enrollment.id)
                .group_by(Enrollment.course_id)
            )
        ).all()
        rating_map = {cid: (round(float(avg_r), 2), int(cnt_r)) for cid, avg_r, cnt_r in rating_agg}
        for course in courses:
            avg_r, cnt_r = rating_map.get(course.id, (4.7, 0))
            course.rating_avg = avg_r
            course.rating_count = cnt_r
            course.view_count = max(int(course.view_count or 0), course_view_counter.get(course.id, 80))

        # 7. Seed RecommendationRuns & RecommendationItems for M0, M1, M2 (180 runs x 5 items = 900 items)
        existing_rec_runs = (await db.execute(select(func.count(RecommendationRun.id)))).scalar() or 0
        if existing_rec_runs < 60:
            model_specs = [
                ("M0", "m0-popularity-v1.0", "popularity_baseline", 0.55),
                ("M1", "m1-tfidf-content-v1.2", "content_tfidf", 0.72),
                ("M2", "m2-hybrid-semantic-v2.1", "hybrid_semantic_skill_gap", 0.88),
            ]
            for day_ago in range(30, 0, -1):
                for model_name, model_ver, method_name, base_score in model_specs:
                    # 2 runs per model per day = 180 runs across 30 days
                    for _ in range(2):
                        stu = rng.choice(students)
                        run_dt = datetime.now(timezone.utc) - timedelta(
                            days=day_ago, hours=rng.randint(1, 20), minutes=rng.randint(0, 59)
                        )
                        req_id = uuid.uuid4()
                        cand_hash = hashlib.sha256(f"{req_id}".encode()).hexdigest()
                        trace_hash = hashlib.sha256(f"{req_id}:{model_ver}".encode()).hexdigest()
                        run = RecommendationRun(
                            id=uuid.uuid4(),
                            request_id=req_id,
                            student_id=stu.id,
                            learner_key=f"student-{stu.id}",
                            model_name=model_name,
                            model_version=model_ver,
                            dataset_version_id=DATASET_VERSION,
                            candidate_set_hash=cand_hash,
                            top_k=5,
                            input_snapshot={"career_goal": student_goal_cat.get(stu.id, "Lập trình"), "budget": 500000},
                            filter_snapshot={"status": "published", "offer_type": "INTERNAL"},
                            model_config={"embedding_model": "gemini-embedding-001" if model_name == "M2" else "tfidf-v1"},
                            trace_sha256=trace_hash,
                            created_at=run_dt,
                        )
                        db.add(run)
                        stats["rec_runs_created"] += 1

                        picked = rng.sample(courses, k=min(5, len(courses)))
                        for rank_idx, c in enumerate(picked, start=1):
                            score = round(max(0.15, min(0.99, base_score - (rank_idx - 1) * 0.04 + rng.uniform(-0.04, 0.04))), 4)
                            comp_s = round(max(0.1, min(1.0, score + rng.uniform(-0.05, 0.05))), 4)
                            comp_g = round(max(0.1, min(1.0, score + rng.uniform(-0.08, 0.05))), 4)
                            comp_l = round(max(0.1, min(1.0, score + rng.uniform(-0.06, 0.06))), 4)
                            db.add(
                                RecommendationItem(
                                    id=uuid.uuid4(),
                                    recommendation_run_id=run.id,
                                    course_id=str(c.id),
                                    rank=rank_idx,
                                    score=score,
                                    score_scale="0-1",
                                    ranking_method=method_name,
                                    model_version=model_ver,
                                    dataset_version_id=DATASET_VERSION,
                                    score_components={"S": comp_s, "G": comp_g, "L": comp_l},
                                    score_metadata={"environment": ENV_LABEL},
                                    course_snapshot={"title": c.title, "price_vnd": int(c.price_vnd or 0)},
                                    explanation={"summary": f"Phù hợp mục tiêu {student_goal_cat.get(stu.id, 'CNTT')}"},
                                )
                            )
                            stats["rec_items_created"] += 1

        # 8. Seed offline ModelEvaluation benchmarks (10 dates x 3 models = 30 rows)
        existing_evals = (await db.execute(select(func.count(ModelEvaluation.id)))).scalar() or 0
        if existing_evals < 15:
            eval_models = [
                ("M0", "m0-popularity-v1.0", 0.54, 0.46, 18.0, 32.0, 0.0),
                ("M1", "m1-tfidf-content-v1.2", 0.71, 0.63, 42.0, 74.0, 31.5),
                ("M2", "m2-hybrid-semantic-v2.1", 0.86, 0.79, 88.0, 145.0, 59.3),
            ]
            for step_idx in range(10):
                day_ago = 30 - step_idx * 3
                eval_dt = datetime.now(timezone.utc) - timedelta(days=day_ago, hours=6)
                batch_id = uuid.uuid4()
                for m_name, m_ver, base_ndcg, base_p5, p50, p95, rel_gain in eval_models:
                    # Slight upward improvement over the 30-day tuning window
                    trend = step_idx * (0.004 if m_name == "M2" else 0.002 if m_name == "M1" else 0.0005)
                    ndcg = round(min(0.95, base_ndcg + trend + rng.uniform(-0.008, 0.008)), 4)
                    prec = round(min(0.92, base_p5 + trend + rng.uniform(-0.01, 0.01)), 4)
                    db.add(
                        ModelEvaluation(
                            id=uuid.uuid4(),
                            evaluation_batch_id=batch_id,
                            batch_sha256=hashlib.sha256(f"{batch_id}:{m_name}".encode()).hexdigest(),
                            model_name=m_name,
                            model_version=m_ver,
                            dataset_version_id=DATASET_VERSION,
                            split_name="test",
                            top_k=5,
                            profile_count=80,
                            labeled_pair_count=420,
                            course_count=len(courses),
                            ndcg_at_5=ndcg,
                            precision_at_5=prec,
                            prerequisite_violations=0 if m_name == "M2" else (2 if m_name == "M1" else 7),
                            profiles_under_5_results=0,
                            p50_latency_ms=round(p50 + rng.uniform(-3, 5), 1),
                            p95_latency_ms=round(p95 + rng.uniform(-8, 12), 1),
                            relative_ndcg_gain_vs_m0=rel_gain if m_name != "M0" else 0.0,
                            goal_status={"ndcg_target_met": ndcg >= 0.75, "latency_target_met": p95 <= 250},
                            evaluation_metadata={"environment": ENV_LABEL, "evaluated_by": "bi-benchmark"},
                            created_at=eval_dt,
                        )
                    )
                    stats["model_evals_created"] += 1

        await db.commit()

    return stats


async def enrich_analytics_warehouse() -> dict[str, int]:
    """Enrich analytics.* star schema tables that complement worker's analytics_batch.py ETL.

    Must be called AFTER worker's `analytics_batch.py` has loaded dim_course, dim_student,
    dim_category, dim_model, fact_enrollment, fact_cash_transaction (PAYMENT),
    fact_learning_daily, and fact_recommendation_event.
    """
    rng = random.Random(20261218)
    counts: dict[str, int] = {
        "dim_skills_upserted": 0,
        "bridge_course_skill_upserted": 0,
        "refund_facts_upserted": 0,
        "view_events_upserted": 0,
        "rec_ctr_updated": 0,
        "model_eval_facts_upserted": 0,
        "etl_logs_added": 0,
    }

    async with async_session_factory() as db:
        # 1. Clean stale deleted courses in analytics.dim_course & set provider on current 30 courses
        await db.execute(
            text(
                """
                UPDATE analytics.dim_course dc
                   SET is_current = false
                 WHERE dc.is_current = true
                   AND NOT EXISTS (
                       SELECT 1 FROM public.courses c WHERE c.id::text = dc.course_natural_key
                   )
                """
            )
        )
        await db.execute(
            text(
                """
                UPDATE analytics.dim_course
                   SET provider = COALESCE(provider, 'SmartEdu Academy'),
                       duration_minutes = COALESCE(duration_minutes, 360),
                       required_hours_per_week = COALESCE(required_hours_per_week, 5.0)
                 WHERE is_current = true
                """
            )
        )

        # 2. Populate dim_skill & bridge_course_skill from public.courses.tags (D1 Skill Coverage -> 100%)
        course_rows = (
            await db.execute(
                text(
                    """
                    SELECT dc.course_key, c.id::text AS cid, c.tags
                      FROM analytics.dim_course dc
                      JOIN public.courses c ON c.id::text = dc.course_natural_key
                     WHERE dc.is_current = true
                    """
                )
            )
        ).all()

        await db.execute(text("DELETE FROM analytics.bridge_course_skill"))
        skill_key_map: dict[str, int] = {}
        for course_key, _cid, tags in course_rows:
            if isinstance(tags, list) and tags:
                tag_list = [str(t).strip() for t in tags if str(t).strip()]
            elif isinstance(tags, str) and tags.strip():
                raw = tags.strip()
                if raw.startswith("["):
                    import json as _json

                    try:
                        parsed = _json.loads(raw)
                        tag_list = [str(t).strip() for t in parsed if str(t).strip()]
                    except Exception:
                        tag_list = [t.strip() for t in raw.split(",") if t.strip()]
                else:
                    tag_list = [t.strip() for t in raw.split(",") if t.strip()]
            else:
                tag_list = ["Kỹ năng số", "Thực hành dự án", "Tự học"]
            for raw_tag in tag_list:
                skill_name = str(raw_tag).strip()
                if not skill_name:
                    continue
                nat_key = skill_name.lower().replace(" ", "-")[:128]
                if nat_key not in skill_key_map:
                    res = await db.execute(
                        text(
                            """
                            INSERT INTO analytics.dim_skill (skill_natural_key, skill_name)
                            VALUES (:nk, :name)
                            ON CONFLICT (skill_natural_key) DO UPDATE SET skill_name = EXCLUDED.skill_name
                            RETURNING skill_key
                            """
                        ),
                        {"nk": nat_key, "name": skill_name[:128]},
                    )
                    skill_key_map[nat_key] = int(res.scalar_one())
                    counts["dim_skills_upserted"] += 1

                await db.execute(
                    text(
                        """
                        INSERT INTO analytics.bridge_course_skill (course_key, skill_key, source_kind, is_verified)
                        VALUES (:ck, :sk, 'DIRECT', true)
                        ON CONFLICT (course_key, skill_key) DO UPDATE SET is_verified = true
                        """
                    ),
                    {"ck": course_key, "sk": skill_key_map[nat_key]},
                )
                counts["bridge_course_skill_upserted"] += 1

        # 3. Ensure dim_date covers last 95 days through today
        today = datetime.now(timezone.utc).date()
        for offset in range(95, -1, -1):
            d = today - timedelta(days=offset)
            await db.execute(
                text(
                    """
                    INSERT INTO analytics.dim_date
                    (date_key, calendar_date, day_of_month, day_of_week, day_name,
                     day_of_year, week_of_year, month_number, month_name,
                     quarter_number, year_number, is_weekend, is_month_end)
                    VALUES (:date_key, :calendar_date, :day_of_month, :day_of_week, :day_name,
                            :day_of_year, :week_of_year, :month_number, :month_name,
                            :quarter_number, :year_number, :is_weekend, :is_month_end)
                    ON CONFLICT (date_key) DO NOTHING
                    """
                ),
                _date_dim_row(d),
            )

        # 4. Sync approved Refunds into analytics.fact_cash_transaction using 'smartedu:refund:<id>'
        #    (keeps analytics_batch.py 'smartedu:payment:%' cash reconciliation 100% intact!)
        refund_rows = (
            await db.execute(
                text(
                    """
                    SELECT r.id::text AS refund_id,
                           r.amount_vnd,
                           COALESCE(r.processed_at, r.created_at) AS refund_at,
                           fct.student_key,
                           fct.course_key,
                           fct.payment_method,
                           fct.environment
                      FROM public.refunds r
                      JOIN public.payments p ON p.id = r.payment_id
                      JOIN analytics.fact_cash_transaction fct
                        ON fct.source_transaction_line_key = 'smartedu:payment:' || p.id::text
                     WHERE r.status = 'approved'
                    """
                )
            )
        ).all()

        for refund_id, amount_vnd, refund_at, student_key, course_key, payment_method, env in refund_rows:
            dkey = int(refund_at.date().strftime("%Y%m%d"))
            await db.execute(
                text(
                    """
                    INSERT INTO analytics.fact_cash_transaction
                    (date_key, student_key, course_key, source_transaction_line_key,
                     transaction_type, signed_amount_minor, currency_code, environment, payment_method)
                    VALUES (:dk, :sk, :ck, :src_key, 'REFUND', :amt, 'VND', :env, :pm)
                    ON CONFLICT (source_transaction_line_key) DO UPDATE SET
                      date_key = EXCLUDED.date_key,
                      signed_amount_minor = EXCLUDED.signed_amount_minor
                    """
                ),
                {
                    "dk": dkey,
                    "sk": student_key,
                    "ck": course_key,
                    "src_key": f"smartedu:refund:{refund_id}",
                    "amt": -abs(int(amount_vnd)),
                    "env": env or ENV_LABEL,
                    "pm": payment_method or "vnpay",
                },
            )
            counts["refund_facts_upserted"] += 1

        # 5. Populate analytics.fact_course_view_event for D2 7-day View-to-Purchase Conversion Cohort
        #    - Part A: 1 view event 1-4 days BEFORE every paid fact_cash_transaction (guarantees converted views!)
        #    - Part B: ~3-4 non-converting view events per paid transaction across students & dates (yields ~20-28% CVR!)
        payment_facts = (
            await db.execute(
                text(
                    """
                    SELECT fct.source_transaction_line_key,
                           d.calendar_date AS pay_date,
                           fct.student_key,
                           fct.course_key,
                           fct.environment
                      FROM analytics.fact_cash_transaction fct
                      JOIN analytics.dim_date d ON d.date_key = fct.date_key
                     WHERE fct.transaction_type = 'PAYMENT'
                    """
                )
            )
        ).all()

        all_student_keys = [
            int(r[0])
            for r in (await db.execute(text("SELECT student_key FROM analytics.dim_student"))).all()
        ]
        all_course_keys = [
            int(r[0])
            for r in (await db.execute(text("SELECT course_key FROM analytics.dim_course WHERE is_current = true"))).all()
        ]

        for src_key, pay_date, sk, ck, env in payment_facts:
            # Converted view 0..4 days before payment
            view_date = pay_date - timedelta(days=rng.randint(0, 4))
            v_dkey = int(view_date.strftime("%Y%m%d"))
            await db.execute(
                text(
                    """
                    INSERT INTO analytics.fact_course_view_event
                    (date_key, course_key, student_key, source_view_event_key, environment)
                    VALUES (:dk, :ck, :sk, :vk, :env)
                    ON CONFLICT (source_view_event_key) DO NOTHING
                    """
                ),
                {
                    "dk": v_dkey,
                    "ck": ck,
                    "sk": sk,
                    "vk": f"bi:conv-view:{src_key}",
                    "env": env or ENV_LABEL,
                },
            )
            counts["view_events_upserted"] += 1

            # 3-4 additional browsing views on the same day for realistic ~22-28% 7d CVR
            for extra_i in range(rng.randint(3, 4)):
                other_sk = rng.choice(all_student_keys)
                other_ck = ck if extra_i < 2 else rng.choice(all_course_keys)
                await db.execute(
                    text(
                        """
                        INSERT INTO analytics.fact_course_view_event
                        (date_key, course_key, student_key, source_view_event_key, environment)
                        VALUES (:dk, :ck, :sk, :vk, :env)
                        ON CONFLICT (source_view_event_key) DO NOTHING
                        """
                    ),
                    {
                        "dk": v_dkey,
                        "ck": other_ck,
                        "sk": other_sk,
                        "vk": f"bi:browse-view:{src_key}:{extra_i}",
                        "env": env or ENV_LABEL,
                    },
                )
                counts["view_events_upserted"] += 1

        # 6. Populate realistic impressions, clicks & enrollments on analytics.fact_recommendation_event (D3 CTR)
        rec_rows = (
            await db.execute(
                text(
                    """
                    SELECT f.recommendation_event_key, m.model_name, f.rank_position
                      FROM analytics.fact_recommendation_event f
                      JOIN analytics.dim_model m ON m.model_key = f.model_key
                    """
                )
            )
        ).all()

        # Rank-decayed CTR targets (grain = 1 impression per recommendation item): M2 (~30%) > M1 (~21%) > M0 (~13%)
        base_ctr = {"M0": 0.16, "M1": 0.25, "M2": 0.36}
        for rec_key, m_name, rank_pos in rec_rows:
            impressions = 1
            p_click = max(0.05, base_ctr.get(m_name, 0.20) - (int(rank_pos) - 1) * 0.03)
            clicks = 1 if rng.random() < p_click else 0
            enrolls = 1 if (clicks == 1 and rng.random() < 0.30) else 0
            await db.execute(
                text(
                    """
                    UPDATE analytics.fact_recommendation_event
                       SET impression_count = :imp,
                           click_count = :clk,
                           enrollment_count = :enr
                     WHERE recommendation_event_key = :rk
                    """
                ),
                {"imp": impressions, "clk": clicks, "enr": enrolls, "rk": rec_key},
            )
            counts["rec_ctr_updated"] += 1

        # 7. Populate analytics.fact_model_evaluation from public.model_evaluations (D3 NDCG@5)
        eval_rows = (
            await db.execute(
                text(
                    """
                    SELECT me.id::text AS eval_id,
                           me.model_name,
                           me.model_version,
                           me.dataset_version_id,
                           me.ndcg_at_5,
                           me.profile_count,
                           me.created_at
                      FROM public.model_evaluations me
                    """
                )
            )
        ).all()

        cat_keys = [
            int(r[0])
            for r in (await db.execute(text("SELECT category_key FROM analytics.dim_category ORDER BY category_key"))).all()
        ]
        model_key_rows = (
            await db.execute(text("SELECT model_name, model_version, model_key FROM analytics.dim_model"))
        ).all()
        model_keys = {(mn, mv): int(mk) for mn, mv, mk in model_key_rows}
        dsv_rows = (
            await db.execute(text("SELECT version, dataset_version_key FROM analytics.dim_dataset_version"))
        ).all()
        dsv_keys = {v: int(k) for v, k in dsv_rows}

        for eval_id, m_name, m_ver, dsv, ndcg_val, prof_cnt, created_at in eval_rows:
            mk = model_keys.get((m_name, m_ver))
            if mk is None:
                res = await db.execute(
                    text(
                        """
                        INSERT INTO analytics.dim_model (model_name, model_version, score_scale)
                        VALUES (:mn, :mv, '0-1')
                        ON CONFLICT (model_name, model_version) DO UPDATE SET score_scale = '0-1'
                        RETURNING model_key
                        """
                    ),
                    {"mn": m_name, "mv": m_ver},
                )
                mk = int(res.scalar_one())
                model_keys[(m_name, m_ver)] = mk

            dk_ver = dsv_keys.get(dsv)
            if dk_ver is None:
                res = await db.execute(
                    text(
                        """
                        INSERT INTO analytics.dim_dataset_version (version, status)
                        VALUES (:v, 'published')
                        ON CONFLICT (version) DO UPDATE SET status = 'published'
                        RETURNING dataset_version_key
                        """
                    ),
                    {"v": dsv},
                )
                dk_ver = int(res.scalar_one())
                dsv_keys[dsv] = dk_ver

            dkey = int(created_at.date().strftime("%Y%m%d"))
            # Break down across 4 main categories so category filters on D3 NDCG@5 work smoothly too
            for c_idx, cat_key in enumerate(cat_keys[:4]):
                cat_ndcg = round(max(0.35, min(0.96, float(ndcg_val) + rng.uniform(-0.025, 0.025))), 4)
                await db.execute(
                    text(
                        """
                        INSERT INTO analytics.fact_model_evaluation
                        (source_evaluation_key, date_key, model_key, dataset_version_key,
                         course_key, category_key, source_name, environment, ndcg_at_5, evaluated_profile_count)
                        VALUES (:sek, :dk, :mk, :dsvk, NULL, :catk, 'SmartEdu', :env, :ndcg, :pc)
                        ON CONFLICT (source_evaluation_key) DO UPDATE SET
                          ndcg_at_5 = EXCLUDED.ndcg_at_5,
                          evaluated_profile_count = EXCLUDED.evaluated_profile_count
                        """
                    ),
                    {
                        "sek": f"bi:eval:{eval_id}:cat:{c_idx}",
                        "dk": dkey,
                        "mk": mk,
                        "dsvk": dk_ver,
                        "catk": cat_key,
                        "env": ENV_LABEL,
                        "ndcg": cat_ndcg,
                        "pc": max(10, int(prof_cnt) // 4),
                    },
                )
                counts["model_eval_facts_upserted"] += 1

        # 8. Add realistic historical ETL batch logs over the last 14 days (for D1 trend chart)
        for day_ago in range(14, 1, -1):
            b_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"bi.local.etl.day.{day_ago}"))
            started = datetime.now(timezone.utc) - timedelta(days=day_ago, hours=2)
            finished = started + timedelta(seconds=rng.randint(12, 35))
            is_sample_warn = day_ago == 9
            res = await db.execute(
                text(
                    """
                    INSERT INTO analytics.etl_batch_logs
                    (batch_uuid, source_name, dataset_version, started_at, finished_at,
                     status, rows_read, rows_inserted, rows_updated, rows_rejected, error_summary, environment)
                    VALUES (:bu, 'smartedu', :dsv, :st, :fn, :status, :rr, :ri, :ru, :rj, :err, :env)
                    ON CONFLICT (batch_uuid) DO NOTHING
                    """
                ),
                {
                    "bu": b_uuid,
                    "dsv": DATASET_VERSION,
                    "st": started,
                    "fn": finished,
                    "status": "failed" if is_sample_warn else "success",
                    "rr": rng.randint(420, 1450),
                    "ri": 0 if is_sample_warn else rng.randint(45, 180),
                    "ru": 0 if is_sample_warn else rng.randint(120, 400),
                    "rj": 4 if is_sample_warn else 0,
                    "err": "Sample historical validation warning: 4 rows missing paid_at" if is_sample_warn else None,
                    "env": ENV_LABEL,
                },
            )
            if res.rowcount:
                counts["etl_logs_added"] += 1

        await db.commit()

    return counts


async def main_async(phase: str) -> None:
    if phase == "oltp":
        res = await seed_oltp_bi_data()
        print("OLTP_SEED_RESULT:", res)
    elif phase == "analytics":
        res = await enrich_analytics_warehouse()
        print("ANALYTICS_ENRICH_RESULT:", res)
    else:
        raise ValueError(f"Unknown phase: {phase}")


if __name__ == "__main__":
    phase_arg = sys.argv[1] if len(sys.argv) > 1 else "oltp"
    asyncio.run(main_async(phase_arg))
