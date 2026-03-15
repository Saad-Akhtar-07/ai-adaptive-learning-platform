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


recommendation_model_module = _load_recommendation_module()
model = recommendation_model_module.create_default_model()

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


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
