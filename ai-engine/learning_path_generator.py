"""Learning path generator for personalized adaptive learning sequences.

This module creates structured, progressive learning paths that:
- Start from weak topics and progress toward learning goals
- Gradually increase in difficulty
- Include checkpoints and milestones for progress tracking
- Suggest resources in an optimal sequence
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List


@dataclass(frozen=True)
class PathMilestone:
    """A milestone in a learning path."""

    milestone_id: str
    title: str
    weeks: int
    topics: List[str]
    target_level: str
    estimated_hours: int
    description: str


@dataclass(frozen=True)
class LearningPath:
    """A complete personalized learning path for a student."""

    path_id: str
    student_id: str
    goal: str
    current_level: str
    target_level: str
    duration_weeks: int
    milestones: List[PathMilestone]
    total_estimated_hours: int


class LearningPathGenerator:
    """Generates personalized learning paths based on student profiles."""

    def __init__(self) -> None:
        """Initialize the path generator with progression templates."""
        # Define how to progress from one level to another
        self.level_progression = {
            "beginner": ["beginner", "intermediate", "advanced"],
            "intermediate": ["intermediate", "advanced"],
            "advanced": ["advanced"],
        }

        # Topic difficulty mappings
        self.topic_progression = {
            "python": ["python basics", "python loops", "object-oriented python", "async python"],
            "machine learning": [
                "ml basics",
                "supervised learning",
                "unsupervised learning",
                "deep learning",
            ],
            "math": ["arithmetic", "algebra", "statistics", "linear algebra"],
            "backend": ["rest apis", "fastapi", "databases", "system design"],
            "data": ["data types", "data structures", "data analysis", "big data"],
        }

    def generate_path(
        self,
        student_id: str,
        weak_topics: List[str],
        goals: List[str],
        current_level: str,
        target_level: str = "advanced",
        weeks_available: int = 12,
    ) -> LearningPath:
        """Generate a personalized learning path for a student.

        Args:
            student_id: Unique student identifier
            weak_topics: Topics where student needs improvement
            goals: Learning goals/topics to focus on
            current_level: Current skill level (beginner, intermediate, advanced)
            target_level: Target skill level
            weeks_available: Weeks available to complete the path

        Returns:
            LearningPath: Complete structured learning path
        """
        path_id = f"path-{student_id}-{len(goals)}-topics"

        # Determine milestones based on weak topics and goals
        milestones = self._create_milestones(
            weak_topics=weak_topics,
            goals=goals,
            current_level=current_level,
            weeks_available=weeks_available,
        )

        total_hours = sum(m.estimated_hours for m in milestones)

        return LearningPath(
            path_id=path_id,
            student_id=student_id,
            goal=", ".join(goals) if goals else "General learning",
            current_level=current_level,
            target_level=target_level,
            duration_weeks=weeks_available,
            milestones=milestones,
            total_estimated_hours=total_hours,
        )

    def _create_milestones(
        self,
        weak_topics: List[str],
        goals: List[str],
        current_level: str,
        weeks_available: int,
    ) -> List[PathMilestone]:
        """Create progressive milestones for the learning path."""
        milestones = []
        focus_topics = weak_topics + goals
        unique_topics = sorted(set(topic.lower() for topic in focus_topics))

        if not unique_topics:
            unique_topics = ["general learning"]

        # Phase 1: Foundation (40% of time)
        weeks_phase1 = max(1, int(weeks_available * 0.4))
        milestones.append(
            PathMilestone(
                milestone_id=f"m1-foundation",
                title="Foundation Phase: Strengthen Weak Areas",
                weeks=weeks_phase1,
                topics=weak_topics[:2] if weak_topics else unique_topics[:2],
                target_level="beginner" if current_level == "beginner" else "intermediate",
                estimated_hours=weeks_phase1 * 6,
                description="Build solid foundation in core concepts before advancing.",
            )
        )

        # Phase 2: Development (35% of time)
        weeks_phase2 = max(1, int(weeks_available * 0.35))
        milestones.append(
            PathMilestone(
                milestone_id=f"m2-development",
                title="Development Phase: Skill Advancement",
                weeks=weeks_phase2,
                topics=unique_topics[len(weak_topics[:2]) : len(weak_topics[:2]) + 2]
                if len(unique_topics) > 2
                else unique_topics,
                target_level="intermediate" if current_level == "beginner" else "advanced",
                estimated_hours=weeks_phase2 * 8,
                description="Apply knowledge to intermediate-level projects and problems.",
            )
        )

        # Phase 3: Mastery (25% of time)
        weeks_phase3 = weeks_available - weeks_phase1 - weeks_phase2
        if weeks_phase3 > 0:
            milestones.append(
                PathMilestone(
                    milestone_id=f"m3-mastery",
                    title="Mastery Phase: Advanced Goals",
                    weeks=weeks_phase3,
                    topics=goals if goals else unique_topics[-2:],
                    target_level="advanced",
                    estimated_hours=weeks_phase3 * 10,
                    description="Deep dive into learning goals with advanced topics and real-world projects.",
                )
            )

        return milestones

    @staticmethod
    def estimate_completion_date(
        start_date: str, total_weeks: int
    ) -> str:
        """Simple helper to estimate completion date (YYYY-MM-DD format)."""
        from datetime import datetime, timedelta

        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            end = start + timedelta(weeks=total_weeks)
            return end.strftime("%Y-%m-%d")
        except ValueError:
            return "N/A"


def create_default_generator() -> LearningPathGenerator:
    """Factory function to create a path generator instance."""
    return LearningPathGenerator()
