"""Build evidence-linked, deterministic explanations for ranked courses."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping, Sequence

from src.recommendations.m2_hybrid import M2ScoreComponents
from src.recommendations.tfidf_baseline import CourseDocument


@dataclass(frozen=True)
class ExplanationEvidence:
    field: str
    value: object
    source: str


@dataclass(frozen=True)
class CourseExplanation:
    course_id: str
    reason_codes: tuple[str, ...]
    evidence: tuple[ExplanationEvidence, ...]
    missing_fields_warning: tuple[str, ...]


def build_course_explanation(
    *,
    course: CourseDocument,
    learner_skill_ids: Sequence[str] | None = None,
    target_skill_ids: Sequence[str] | None = None,
    required_prerequisite_skill_ids: Sequence[str] | None = None,
    completed_prerequisite_skill_ids: Sequence[str] | None = None,
    target_level: str | None = None,
    score_components: M2ScoreComponents | None = None,
    price_amount: Decimal | int | float | None = None,
    price_currency: str | None = None,
    duration_minutes: int | None = None,
    source_fields: Mapping[str, str] | None = None,
    missing_fields: Sequence[str] = (),
) -> CourseExplanation:
    """Explain only facts supplied to this call; never synthesize unsupported claims.

    `source_fields` maps evidence field names to stable source references such as
    `dataset:v3/course:abc/skills` or `profile:request-uuid/target_level`.
    """
    sources = dict(source_fields or {})
    evidence: list[ExplanationEvidence] = []
    reasons: list[str] = []

    known_skills = None if course.skill_ids is None else set(course.skill_ids)
    if target_skill_ids is not None and learner_skill_ids is not None and known_skills is not None:
        gaps = sorted(set(target_skill_ids) - set(learner_skill_ids))
        added = sorted(set(gaps) & known_skills)
        if added:
            reasons.append("adds_target_skills")
            evidence.append(ExplanationEvidence("skill_ids", added, sources.get("skill_ids", "course.skill_ids")))
    elif target_skill_ids is None or learner_skill_ids is None or known_skills is None:
        if "skill_ids" not in missing_fields:
            missing_fields = (*missing_fields, "skill_ids")

    if target_level is not None and course.level is not None:
        reasons.append("level_fit_available")
        evidence.extend((
            ExplanationEvidence("target_level", target_level, sources.get("target_level", "profile.target_level")),
            ExplanationEvidence("course.level", course.level, sources.get("course.level", "course.level")),
        ))
    elif "target_level" not in missing_fields:
        missing_fields = (*missing_fields, "target_level")

    if required_prerequisite_skill_ids is not None and completed_prerequisite_skill_ids is not None:
        required = set(required_prerequisite_skill_ids)
        completed = set(completed_prerequisite_skill_ids)
        if required and required <= completed:
            reasons.append("prerequisites_completed")
            evidence.append(ExplanationEvidence(
                "completed_prerequisite_skill_ids",
                sorted(required),
                sources.get("completed_prerequisite_skill_ids", "profile.completed_skill_ids"),
            ))

    if price_amount is not None and price_currency is not None:
        reasons.append("price_known")
        evidence.extend((
            ExplanationEvidence("price_amount", str(price_amount), sources.get("price_amount", "course.price_amount")),
            ExplanationEvidence("price_currency", price_currency, sources.get("price_currency", "course.price_currency")),
        ))
    elif "price" not in missing_fields:
        missing_fields = (*missing_fields, "price")

    if duration_minutes is not None:
        if duration_minutes < 0:
            raise ValueError("duration_minutes must be non-negative")
        reasons.append("duration_known")
        evidence.append(ExplanationEvidence("duration_minutes", duration_minutes, sources.get("duration_minutes", "course.duration_minutes")))
    elif "duration_minutes" not in missing_fields:
        missing_fields = (*missing_fields, "duration_minutes")

    if score_components is not None:
        for component, value in score_components.as_dict().items():
            if value is not None:
                reasons.append(f"score_component_{component}")
                evidence.append(ExplanationEvidence(f"score_components.{component}", value, sources.get(f"score_components.{component}", "ranker.output")))

    if course.title:
        evidence.append(ExplanationEvidence("title", course.title, sources.get("title", "course.title")))
    return CourseExplanation(
        course_id=course.course_id,
        reason_codes=tuple(reasons),
        evidence=tuple(evidence),
        missing_fields_warning=tuple(dict.fromkeys(missing_fields)),
    )
