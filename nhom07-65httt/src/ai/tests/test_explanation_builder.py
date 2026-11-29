from src.recommendations.explanation_builder import build_course_explanation
from src.recommendations.m2_hybrid import M2ScoreComponents
from src.recommendations.tfidf_baseline import CourseDocument


def test_explanation_contains_only_supported_evidence_and_missing_warnings():
    explanation = build_course_explanation(
        course=CourseDocument(
            "course-1", "SQL Basics", skill_ids=("sql",), level="BEGINNER"
        ),
        learner_skill_ids=(),
        target_skill_ids=("sql", "python"),
        required_prerequisite_skill_ids=("intro-sql",),
        target_level="BEGINNER",
        completed_prerequisite_skill_ids=("intro-sql",),
        score_components=M2ScoreComponents(
            semantic=0.8,
            skill_coverage=0.5,
            level_fit=1.0,
            effective_weights=(0.5, 0.35, 0.15),
            score=70.5,
            completeness="complete",
        ),
        source_fields={"skill_ids": "dataset:v1/course:course-1/skill_ids"},
    )

    assert explanation.course_id == "course-1"
    assert "adds_target_skills" in explanation.reason_codes
    assert "prerequisites_completed" in explanation.reason_codes
    assert {item.field for item in explanation.evidence} >= {
        "skill_ids", "target_level", "course.level", "score_components.S"
    }
    assert "price" in explanation.missing_fields_warning
    assert "duration_minutes" in explanation.missing_fields_warning
    assert all(item.source for item in explanation.evidence)
