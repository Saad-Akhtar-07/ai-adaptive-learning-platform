"""Recommendation engine for adaptive learning resources.

This module provides a lightweight, explainable recommendation model that:
- scores learning resources against a student profile
- balances topic relevance, preferred format, and level alignment
- returns human-readable reasons for each recommendation
"""

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt
from typing import Dict, List


@dataclass(frozen=True)
class LearningResource:
    """A structured resource used by the recommendation model."""

    id: str
    title: str
    topics: List[str]
    difficulty: str
    format: str
    estimated_minutes: int


class RecommendationModel:
    """Simple content-based recommender with explainable scoring."""

    def __init__(self, resources: List[LearningResource]) -> None:
        if not resources:
            raise ValueError("resources cannot be empty")
        self.resources = resources
        self._topic_vocabulary = sorted(
            {topic.lower() for resource in resources for topic in resource.topics}
        )

    @staticmethod
    def _cosine_similarity(vec_a: Dict[str, float], vec_b: Dict[str, float]) -> float:
        numerator = sum(vec_a.get(key, 0.0) * vec_b.get(key, 0.0) for key in vec_a)
        norm_a = sqrt(sum(value * value for value in vec_a.values()))
        norm_b = sqrt(sum(value * value for value in vec_b.values()))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return numerator / (norm_a * norm_b)

    def _build_student_vector(self, weak_topics: List[str], goals: List[str]) -> Dict[str, float]:
        vector = {topic: 0.0 for topic in self._topic_vocabulary}

        for topic in weak_topics:
            key = topic.lower().strip()
            if key in vector:
                vector[key] += 1.8

        for topic in goals:
            key = topic.lower().strip()
            if key in vector:
                vector[key] += 1.0

        return vector

    @staticmethod
    def _level_score(student_level: str, resource_level: str) -> float:
        levels = {"beginner": 0, "intermediate": 1, "advanced": 2}
        student_rank = levels.get(student_level.lower(), 1)
        resource_rank = levels.get(resource_level.lower(), 1)
        distance = abs(student_rank - resource_rank)
        return {0: 1.0, 1: 0.6}.get(distance, 0.25)

    @staticmethod
    def _format_score(preferred_format: str, resource_format: str) -> float:
        if not preferred_format:
            return 0.5
        return 1.0 if preferred_format.lower() == resource_format.lower() else 0.4

    def recommend(
        self,
        *,
        weak_topics: List[str],
        goals: List[str],
        student_level: str,
        preferred_format: str,
        top_k: int = 5,
        min_score: float = 0.15,
    ) -> List[Dict[str, object]]:
        """Return top recommendations ranked by weighted relevance score."""

        student_vector = self._build_student_vector(weak_topics=weak_topics, goals=goals)

        scored_resources: List[Dict[str, object]] = []
        for resource in self.resources:
            resource_vector = {
                topic: (1.0 if topic in [t.lower() for t in resource.topics] else 0.0)
                for topic in self._topic_vocabulary
            }

            topic_similarity = self._cosine_similarity(student_vector, resource_vector)
            level_alignment = self._level_score(student_level, resource.difficulty)
            format_alignment = self._format_score(preferred_format, resource.format)

            total_score = (
                0.65 * topic_similarity
                + 0.25 * level_alignment
                + 0.10 * format_alignment
            )

            matching_topics = sorted(
                set(topic.lower() for topic in resource.topics)
                .intersection(topic.lower() for topic in weak_topics + goals)
            )
            reason = (
                f"Matches your focus on {', '.join(matching_topics)}"
                if matching_topics
                else "Useful next-step topic expansion"
            )

            if total_score >= min_score:
                scored_resources.append(
                    {
                        "id": resource.id,
                        "title": resource.title,
                        "format": resource.format,
                        "difficulty": resource.difficulty,
                        "estimated_minutes": resource.estimated_minutes,
                        "score": round(total_score, 4),
                        "reason": reason,
                    }
                )

        scored_resources.sort(key=lambda item: item["score"], reverse=True)
        return scored_resources[: max(1, top_k)]


def create_default_model() -> RecommendationModel:
    """Factory for a starter model using curated sample resources."""

    resources = [
        LearningResource(
            id="res-python-loops",
            title="Python Loops and Iteration Patterns",
            topics=["python", "loops", "problem solving"],
            difficulty="beginner",
            format="video",
            estimated_minutes=20,
        ),
        LearningResource(
            id="res-linear-algebra-intro",
            title="Linear Algebra for ML",
            topics=["math", "linear algebra", "machine learning"],
            difficulty="intermediate",
            format="article",
            estimated_minutes=35,
        ),
        LearningResource(
            id="res-fastapi-crash-course",
            title="FastAPI API Design Workshop",
            topics=["python", "fastapi", "backend"],
            difficulty="intermediate",
            format="project",
            estimated_minutes=50,
        ),
        LearningResource(
            id="res-recommender-basics",
            title="Recommendation Systems Fundamentals",
            topics=["machine learning", "recommendation", "data"],
            difficulty="advanced",
            format="article",
            estimated_minutes=40,
        ),
        LearningResource(
            id="res-ml-feature-engineering",
            title="Feature Engineering Lab",
            topics=["machine learning", "data", "python"],
            difficulty="intermediate",
            format="project",
            estimated_minutes=60,
        ),
        LearningResource(
            id="res-statistics-probability",
            title="Probability for Data Science",
            topics=["math", "statistics", "machine learning"],
            difficulty="beginner",
            format="video",
            estimated_minutes=30,
        ),
    ]

    return RecommendationModel(resources=resources)
