"""Skill assessment engine for learner proficiency estimation.

This module evaluates topic-level and overall learner proficiency using
assessment attempts, then returns strengths, gaps, and recommended next steps.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class AssessmentAttempt:
    """A learner's attempt on a single topic assessment."""

    topic: str
    score: float
    difficulty: str
    time_spent_minutes: int


class SkillAssessmentEngine:
    """Rule-based skill assessment engine with explainable outputs."""

    def __init__(self) -> None:
        self._difficulty_weights = {
            "beginner": 1.0,
            "intermediate": 1.2,
            "advanced": 1.4,
        }

    @staticmethod
    def _normalize_score(score: float) -> float:
        return max(0.0, min(100.0, score))

    def _weight_for_difficulty(self, difficulty: str) -> float:
        return self._difficulty_weights.get(difficulty.lower(), 1.0)

    @staticmethod
    def _proficiency_band(score: float) -> str:
        if score >= 85:
            return "expert"
        if score >= 70:
            return "proficient"
        if score >= 50:
            return "developing"
        return "beginner"

    def assess(
        self,
        attempts: List[AssessmentAttempt],
        target_topics: List[str],
    ) -> Dict[str, object]:
        """Return a structured skill assessment for the learner.

        Args:
            attempts: Past assessment attempts across topics.
            target_topics: Topics expected in the learner's path or goals.
        """
        if not attempts:
            return {
                "overall_score": 0.0,
                "overall_proficiency": "beginner",
                "topic_breakdown": [],
                "strengths": [],
                "gaps": sorted(set(topic.lower() for topic in target_topics)),
                "recommended_next_steps": [
                    "Start with beginner-level diagnostic quizzes for your target topics."
                ],
            }

        topic_buckets: Dict[str, List[AssessmentAttempt]] = {}
        for attempt in attempts:
            topic_key = attempt.topic.lower().strip()
            topic_buckets.setdefault(topic_key, []).append(attempt)

        topic_breakdown = []
        weighted_totals = []

        for topic, topic_attempts in sorted(topic_buckets.items()):
            weighted_sum = 0.0
            weight_sum = 0.0
            avg_time = 0

            for attempt in topic_attempts:
                normalized = self._normalize_score(attempt.score)
                weight = self._weight_for_difficulty(attempt.difficulty)
                weighted_sum += normalized * weight
                weight_sum += weight
                avg_time += max(0, attempt.time_spent_minutes)

            topic_score = round(weighted_sum / weight_sum, 2) if weight_sum else 0.0
            avg_time = int(avg_time / len(topic_attempts)) if topic_attempts else 0
            topic_proficiency = self._proficiency_band(topic_score)

            weighted_totals.append(topic_score)
            topic_breakdown.append(
                {
                    "topic": topic,
                    "score": topic_score,
                    "proficiency": topic_proficiency,
                    "attempt_count": len(topic_attempts),
                    "avg_time_spent_minutes": avg_time,
                }
            )

        overall_score = round(sum(weighted_totals) / len(weighted_totals), 2)
        overall_proficiency = self._proficiency_band(overall_score)

        strengths = [item["topic"] for item in topic_breakdown if item["score"] >= 80.0]

        gap_candidates = {item["topic"] for item in topic_breakdown if item["score"] < 65.0}
        target_topic_set = {topic.lower().strip() for topic in target_topics}
        missing_targets = target_topic_set.difference({item["topic"] for item in topic_breakdown})
        gaps = sorted(gap_candidates.union(missing_targets))

        recommendations: List[str] = []
        if gaps:
            recommendations.append(
                f"Focus on reinforcement for: {', '.join(gaps[:4])}."
            )
        if overall_score < 70:
            recommendations.append(
                "Schedule 3 short practice sessions per week and re-assess in 2 weeks."
            )
        else:
            recommendations.append(
                "Start intermediate or project-based exercises for your strongest topics."
            )

        return {
            "overall_score": overall_score,
            "overall_proficiency": overall_proficiency,
            "topic_breakdown": topic_breakdown,
            "strengths": strengths,
            "gaps": gaps,
            "recommended_next_steps": recommendations,
        }


def create_default_assessment_engine() -> SkillAssessmentEngine:
    """Factory for the default skill assessment engine."""
    return SkillAssessmentEngine()
