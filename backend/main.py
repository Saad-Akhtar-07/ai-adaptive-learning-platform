"""FastAPI entrypoint for the AI Adaptive Learning Platform backend."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import List

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field


def _load_recommendation_module():
    """Load ai-engine/recommendation_model.py from a hyphenated folder name."""

    module_path = (
        Path(__file__).resolve().parent.parent / "ai-engine" / "recommendation_model.py"
    )
    spec = importlib.util.spec_from_file_location("recommendation_model", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {module_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_learning_path_module():
    """Load ai-engine/learning_path_generator.py from a hyphenated folder name."""

    module_path = (
        Path(__file__).resolve().parent.parent / "ai-engine" / "learning_path_generator.py"
    )
    spec = importlib.util.spec_from_file_location("learning_path_generator", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {module_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_skill_assessment_module():
    """Load ai-engine/skill_assessment_engine.py from a hyphenated folder name."""

    module_path = (
        Path(__file__).resolve().parent.parent / "ai-engine" / "skill_assessment_engine.py"
    )
    spec = importlib.util.spec_from_file_location("skill_assessment_engine", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {module_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


recommendation_model_module = _load_recommendation_module()
model = recommendation_model_module.create_default_model()

learning_path_module = _load_learning_path_module()
path_generator = learning_path_module.create_default_generator()

skill_assessment_module = _load_skill_assessment_module()
assessment_engine = skill_assessment_module.create_default_assessment_engine()

app = FastAPI(
    title="AI Adaptive Learning Platform API",
    version="0.1.0",
    description=(
        "API for personalized learning recommendations based on student profile, "
        "knowledge gaps, and goals."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StudentProfileRequest(BaseModel):
    student_id: str = Field(..., min_length=2, max_length=64)
    weak_topics: List[str] = Field(default_factory=list)
    goals: List[str] = Field(default_factory=list)
    level: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced)$")
    preferred_format: str = Field(default="article")
    top_k: int = Field(default=5, ge=1, le=20)


class RecommendationResponse(BaseModel):
    id: str
    title: str
    format: str
    difficulty: str
    estimated_minutes: int
    score: float
    reason: str


class RecommendationEnvelope(BaseModel):
    student_id: str
    recommendations: List[RecommendationResponse]
    generated_by: str


class PathMilestoneResponse(BaseModel):
    milestone_id: str
    title: str
    weeks: int
    topics: List[str]
    target_level: str
    estimated_hours: int
    description: str


class LearningPathRequest(BaseModel):
    student_id: str = Field(..., min_length=2, max_length=64)
    weak_topics: List[str] = Field(default_factory=list)
    goals: List[str] = Field(default_factory=list)
    level: str = Field(default="intermediate", pattern="^(beginner|intermediate|advanced)$")
    target_level: str = Field(default="advanced", pattern="^(beginner|intermediate|advanced)$")
    weeks_available: int = Field(default=12, ge=4, le=52)


class LearningPathResponse(BaseModel):
    path_id: str
    student_id: str
    goal: str
    current_level: str
    target_level: str
    duration_weeks: int
    milestones: List[PathMilestoneResponse]
    total_estimated_hours: int


class TopicAttemptRequest(BaseModel):
    topic: str = Field(..., min_length=1, max_length=64)
    score: float = Field(..., ge=0, le=100)
    difficulty: str = Field(default="beginner", pattern="^(beginner|intermediate|advanced)$")
    time_spent_minutes: int = Field(default=10, ge=1, le=240)


class SkillAssessmentRequest(BaseModel):
    student_id: str = Field(..., min_length=2, max_length=64)
    target_topics: List[str] = Field(default_factory=list)
    attempts: List[TopicAttemptRequest] = Field(default_factory=list)


class TopicAssessmentResponse(BaseModel):
    topic: str
    score: float
    proficiency: str
    attempt_count: int
    avg_time_spent_minutes: int


class SkillAssessmentResponse(BaseModel):
    student_id: str
    overall_score: float
    overall_proficiency: str
    topic_breakdown: List[TopicAssessmentResponse]
    strengths: List[str]
    gaps: List[str]
    recommended_next_steps: List[str]
    generated_by: str


@app.get("/")
def root() -> dict:
    return {
        "service": "AI Adaptive Learning Platform",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.post("/api/v1/recommendations", response_model=RecommendationEnvelope)
def get_recommendations(payload: StudentProfileRequest) -> RecommendationEnvelope:
    recommendations = model.recommend(
        weak_topics=payload.weak_topics,
        goals=payload.goals,
        student_level=payload.level,
        preferred_format=payload.preferred_format,
        top_k=payload.top_k,
    )

    return RecommendationEnvelope(
        student_id=payload.student_id,
        recommendations=[RecommendationResponse(**item) for item in recommendations],
        generated_by="recommendation_model_v1",
    )


@app.post("/api/v1/learning-paths", response_model=LearningPathResponse)
def generate_learning_path(payload: LearningPathRequest) -> LearningPathResponse:
    """Generate a personalized learning path for a student.

    Creates a structured, multi-phase learning path that progressively guides
    the student from their current level through weak topics toward their goals.
    """
    learning_path = path_generator.generate_path(
        student_id=payload.student_id,
        weak_topics=payload.weak_topics,
        goals=payload.goals,
        current_level=payload.level,
        target_level=payload.target_level,
        weeks_available=payload.weeks_available,
    )

    return LearningPathResponse(
        path_id=learning_path.path_id,
        student_id=learning_path.student_id,
        goal=learning_path.goal,
        current_level=learning_path.current_level,
        target_level=learning_path.target_level,
        duration_weeks=learning_path.duration_weeks,
        milestones=[
            PathMilestoneResponse(
                milestone_id=m.milestone_id,
                title=m.title,
                weeks=m.weeks,
                topics=m.topics,
                target_level=m.target_level,
                estimated_hours=m.estimated_hours,
                description=m.description,
            )
            for m in learning_path.milestones
        ],
        total_estimated_hours=learning_path.total_estimated_hours,
    )


@app.post("/api/v1/skill-assessment", response_model=SkillAssessmentResponse)
def generate_skill_assessment(payload: SkillAssessmentRequest) -> SkillAssessmentResponse:
    """Evaluate learner proficiency and identify strengths and gaps."""
    assessment_attempts = [
        skill_assessment_module.AssessmentAttempt(
            topic=attempt.topic,
            score=attempt.score,
            difficulty=attempt.difficulty,
            time_spent_minutes=attempt.time_spent_minutes,
        )
        for attempt in payload.attempts
    ]

    result = assessment_engine.assess(
        attempts=assessment_attempts,
        target_topics=payload.target_topics,
    )

    return SkillAssessmentResponse(
        student_id=payload.student_id,
        overall_score=result["overall_score"],
        overall_proficiency=result["overall_proficiency"],
        topic_breakdown=[TopicAssessmentResponse(**item) for item in result["topic_breakdown"]],
        strengths=result["strengths"],
        gaps=result["gaps"],
        recommended_next_steps=result["recommended_next_steps"],
        generated_by="skill_assessment_engine_v1",
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
