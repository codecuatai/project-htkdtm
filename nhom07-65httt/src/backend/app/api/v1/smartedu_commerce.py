from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.dependencies.auth import get_current_user
from app.dependencies.db import get_db
from app.models.course import Course
from app.models.enrollment import Enrollment
from app.models.payment import Payment
from app.models.smartedu import LearningEvent
from app.models.user import User

router = APIRouter()

COUPON_RATES: dict[str, float] = {
    "SMARTEDU10": 0.10,
    "SV2026": 0.20,
}


class TrackEventRequest(BaseModel):
    event_type: str = Field(..., min_length=1, max_length=64)
    course_id: str = Field(..., min_length=1, max_length=128)
    lesson_id: str | None = Field(default=None, max_length=128)
    run_id: str | None = Field(default=None, max_length=128)
    rank: int | None = Field(default=None, ge=1)
    model_version: str | None = Field(default=None, max_length=64)
    duration_seconds: int | None = Field(default=None, ge=0)
    metadata: dict[str, Any] | None = None
    occurred_at: str | None = None


class LockedItem(BaseModel):
    course_id: UUID
    unit_price: int | None = None


class OrderCheckoutRequest(BaseModel):
    course_ids: list[UUID] = Field(..., min_length=1)
    locked_items: list[LockedItem] = Field(default_factory=list)
    coupon_code: str | None = Field(default=None, max_length=64)
    payment_method: str = Field(default="vnpay", max_length=50)


@router.post("/events/track", status_code=status.HTTP_202_ACCEPTED)
async def track_learning_event(
    payload: TrackEventRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    occurred = datetime.now(timezone.utc).replace(tzinfo=None)
    if payload.occurred_at:
        try:
            parsed = datetime.fromisoformat(payload.occurred_at.replace("Z", "+00:00"))
            occurred = parsed.astimezone(timezone.utc).replace(tzinfo=None)
        except ValueError:
            pass

    event = LearningEvent(
        user_id=current_user.id,
        event_type=payload.event_type.strip(),
        course_id=payload.course_id.strip(),
        lesson_id=payload.lesson_id,
        run_id=payload.run_id,
        rank=payload.rank,
        model_version=payload.model_version,
        duration_seconds=payload.duration_seconds,
        metadata_json=payload.metadata,
        occurred_at=occurred,
    )
    db.add(event)
    await db.commit()
    return {"status": "accepted", "event_id": str(event.id)}


@router.post("/orders/checkout", status_code=status.HTTP_201_CREATED)
async def checkout_cart_order(
    payload: OrderCheckoutRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    unique_ids = list(dict.fromkeys(payload.course_ids))
    courses_res = await db.execute(
        select(Course).where(Course.id.in_(unique_ids), Course.status == "published")
    )
    courses = list(courses_res.scalars().all())
    if not courses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy khóa học nội bộ hợp lệ để thanh toán.",
        )

    coupon = (payload.coupon_code or "").strip().upper()
    discount_rate = COUPON_RATES.get(coupon, 0.0)
    method = (payload.payment_method or "vnpay").strip().lower()
    if method not in {"vnpay", "momo", "free", "sandbox"}:
        method = "vnpay"

    order_ref = f"SE-{uuid4().hex[:12].upper()}"
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    is_sandbox_paid = bool(settings.ENABLE_MOCK_PAYMENT) or all(
        int(c.price_vnd or 0) == 0 for c in courses
    )

    total_vnd = 0
    enrolled_course_ids: list[str] = []

    for idx, course in enumerate(courses):
        base_price = int(course.price_vnd or 0)
        final_price = max(0, round(base_price * (1.0 - discount_rate)))
        total_vnd += final_price

        existing_enr = (
            await db.execute(
                select(Enrollment).where(
                    Enrollment.student_id == current_user.id,
                    Enrollment.course_id == course.id,
                )
            )
        ).scalar_one_or_none()

        enrollment = existing_enr
        if is_sandbox_paid:
            if enrollment is None:
                enrollment = Enrollment(
                    student_id=current_user.id,
                    course_id=course.id,
                    status="active",
                )
                db.add(enrollment)
                await db.flush()
            else:
                enrollment.status = "active"
            enrolled_course_ids.append(str(course.id))

        txn_id = order_ref if idx == 0 else f"{order_ref}-{idx + 1}"
        payment = Payment(
            enrollment_id=enrollment.id if enrollment else None,
            student_id=current_user.id,
            course_id=course.id,
            amount_vnd=final_price,
            payment_method=method,
            transaction_id=txn_id,
            payment_status="paid" if is_sandbox_paid else "pending",
            paid_at=now if is_sandbox_paid else None,
        )
        db.add(payment)

    await db.commit()

    return {
        "order_id": order_ref,
        "transaction_id": order_ref,
        "status": "paid" if is_sandbox_paid else "pending",
        "total_vnd": total_vnd,
        "enrolled_course_ids": enrolled_course_ids,
        "payment_url": None,
    }


@router.get("/payments/verify")
async def verify_payment_status(
    txn_ref: str = Query(..., min_length=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, Any]:
    res = await db.execute(
        select(Payment).where(
            Payment.student_id == current_user.id,
            Payment.transaction_id.like(f"{txn_ref}%"),
        )
    )
    payments = list(res.scalars().all())
    if not payments:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy giao dịch hợp lệ cho tài khoản hiện tại.",
        )

    all_paid = all(p.payment_status in {"paid", "completed", "success"} for p in payments)
    total_amount = sum(int(p.amount_vnd or 0) for p in payments)
    return {
        "txn_ref": txn_ref,
        "verified": all_paid,
        "status": "paid" if all_paid else payments[0].payment_status,
        "amount_vnd": total_amount,
        "course_count": len(payments),
        "message": (
            "Thanh toán sandbox đã được Backend xác nhận thành công. Quyền học đã được cấp cho các khóa trong đơn hàng."
            if all_paid
            else "Giao dịch đang chờ xác nhận hoặc chưa hoàn tất."
        ),
    }
