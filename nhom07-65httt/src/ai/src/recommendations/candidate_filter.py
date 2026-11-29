"""Shared, deterministic hard-constraint filter for M0, M1 and M2."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Collection, Mapping, Sequence

from src.recommendations.tfidf_baseline import CourseDocument, LearnerProfile


OFFER_TYPES = frozenset({"INTERNAL", "EXTERNAL_REFERENCE"})


def _number(value: int | float | Decimal | None, name: str) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError(f"{name} must be a finite non-negative number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{name} must be a finite non-negative number") from exc
    if not result.is_finite() or result < 0:
        raise ValueError(f"{name} must be a finite non-negative number")
    return result


@dataclass(frozen=True)
class CandidateConstraints:
    course_id: str
    approval_status: str | None
    offer_type: str | None
    price_amount: Decimal | int | float | None = None
    price_currency: str | None = None
    required_hours_per_week: Decimal | int | float | None = None
    popularity_score: Decimal | int | float | None = None

    def __post_init__(self) -> None:
        if not self.course_id.strip():
            raise ValueError("course_id must not be empty")
        for field in ("price_amount", "required_hours_per_week", "popularity_score"):
            object.__setattr__(self, field, _number(getattr(self, field), field))
        if self.price_currency is not None:
            currency = self.price_currency.strip().upper()
            if len(currency) != 3 or not currency.isalpha():
                raise ValueError("price_currency must be a three-letter code")
            object.__setattr__(self, "price_currency", currency)


@dataclass(frozen=True)
class LearnerConstraints:
    max_budget_amount: Decimal | int | float | None = None
    budget_currency: str | None = None
    available_hours_per_week: Decimal | int | float | None = None
    purchased_course_ids: Collection[str] | None = None
    enrolled_course_ids: Collection[str] | None = None
    completed_course_ids: Collection[str] | None = None
    allowed_offer_types: Collection[str] | None = None

    def __post_init__(self) -> None:
        for field in ("max_budget_amount", "available_hours_per_week"):
            object.__setattr__(self, field, _number(getattr(self, field), field))
        if self.budget_currency is not None:
            code = self.budget_currency.strip().upper()
            if len(code) != 3 or not code.isalpha():
                raise ValueError("budget_currency must be a three-letter code")
            object.__setattr__(self, "budget_currency", code)
        if self.allowed_offer_types is not None:
            types = frozenset(value.upper() for value in self.allowed_offer_types)
            if not types or types - OFFER_TYPES:
                raise ValueError("allowed_offer_types contains unsupported values")
            object.__setattr__(self, "allowed_offer_types", types)


@dataclass(frozen=True)
class CandidateFilterResult:
    eligible_candidate_ids: tuple[str, ...]
    fallback_candidate_ids: tuple[str, ...]
    missing_fields_warning: tuple[str, ...]
    rejected: Mapping[str, tuple[str, ...]]
    is_cold_start: bool
    fallback_reason: str | None

    def profile_for(self, profile: LearnerProfile) -> LearnerProfile:
        """Return the ranker profile pinned to this shared candidate set."""
        return LearnerProfile(
            learner_key=profile.learner_key,
            goals=profile.goals,
            current_skills=profile.current_skills,
            target_text=profile.target_text,
            candidate_course_ids=self.eligible_candidate_ids,
        )


def filter_candidates(
    candidates: Sequence[CandidateConstraints],
    learner: LearnerConstraints,
    course_prerequisites: Mapping[str, Collection[str] | None],
    *,
    ranker_profile: LearnerProfile,
    fallback_limit: int = 5,
) -> CandidateFilterResult:
    """Apply hard rules once; pass ``profile_for(profile)`` to every ranker.

    Missing optional learner filters are skipped and reported. Unknown or
    unmet prerequisite data always fails closed and is never relaxed by fallback.
    """
    if fallback_limit < 1:
        raise ValueError("fallback_limit must be at least 1")
    ids = [item.course_id for item in candidates]
    if len(ids) != len(set(ids)):
        raise ValueError("candidate course_id values must be unique")

    warnings: list[str] = []
    if learner.max_budget_amount is None:
        warnings.append("max_budget_amount")
    elif learner.budget_currency is None:
        warnings.append("budget_currency")
    if learner.available_hours_per_week is None:
        warnings.append("available_hours_per_week")
    histories = (learner.purchased_course_ids, learner.enrolled_course_ids,
                 learner.completed_course_ids)
    for name, values in zip(("purchased_course_ids", "enrolled_course_ids",
                             "completed_course_ids"), histories):
        if values is None:
            warnings.append(name)
    if learner.allowed_offer_types is None:
        warnings.append("allowed_offer_types")

    cold_start = True
    eligible: list[CandidateConstraints] = []
    rejected: dict[str, tuple[str, ...]] = {}
    for item in candidates:
        reasons: list[str] = []
        if item.approval_status != "approved":
            reasons.append("not_approved")
        allowed = learner.allowed_offer_types or OFFER_TYPES
        if item.offer_type not in allowed:
            reasons.append("offer_type_not_allowed")
        if any(values is not None and item.course_id in values for values in histories):
            reasons.append("already_purchased_enrolled_or_completed")
        if learner.max_budget_amount is not None and learner.budget_currency is not None:
            if item.price_amount is None:
                reasons.append("price_unknown")
            elif item.price_currency is None:
                reasons.append("price_currency_unknown")
            elif item.price_currency != learner.budget_currency:
                reasons.append("currency_mismatch")
            elif item.price_amount > learner.max_budget_amount:
                reasons.append("over_budget")
        if learner.available_hours_per_week is not None:
            if item.required_hours_per_week is None:
                reasons.append("weekly_workload_unknown")
            elif item.required_hours_per_week > learner.available_hours_per_week:
                reasons.append("weekly_workload_exceeds_availability")
        if item.course_id not in course_prerequisites or course_prerequisites[item.course_id] is None:
            reasons.append("prerequisite_data_unknown")
        elif course_prerequisites[item.course_id]:
            completed = learner.completed_course_ids
            if completed is None:
                reasons.append("completed_course_history_unknown")
            else:
                reasons.extend(
                    f"prerequisite_not_completed:{required}"
                    for required in sorted(set(course_prerequisites[item.course_id]) - set(completed))
                )
        if reasons:
            rejected[item.course_id] = tuple(reasons)
        else:
            eligible.append(item)

    eligible.sort(key=lambda item: item.course_id)
    fallback = sorted(
        eligible,
        key=lambda item: (item.popularity_score is None,
                          -(item.popularity_score or Decimal(0)), item.course_id),
    )[:fallback_limit]
    if not eligible:
        reason = "no_eligible_candidates"
        warnings.append(reason)
    else:
        reason = (
            "cold_start"
            if not ranker_profile.goals
            and not ranker_profile.current_skills
            and not (ranker_profile.target_text or "").strip()
            else None
        )
    return CandidateFilterResult(
        eligible_candidate_ids=tuple(item.course_id for item in eligible),
        fallback_candidate_ids=tuple(item.course_id for item in fallback),
        missing_fields_warning=tuple(dict.fromkeys(warnings)),
        rejected=rejected,
        is_cold_start=reason == "cold_start",
        fallback_reason=reason,
    )
