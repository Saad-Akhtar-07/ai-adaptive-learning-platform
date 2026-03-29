# AI Adaptive Learning Platform

An open-source AI-powered adaptive learning system designed to personalize education using machine learning and intelligent recommendation algorithms.

## Project Structure

```text
ai-adaptive-learning-platform
|
|-- backend
|   `-- main.py
|
|-- ai-engine
|   `-- recommendation_model.py
|   `-- learning_path_generator.py
|   `-- skill_assessment_engine.py
|
|-- docs
|   `-- architecture.md
|
`-- README.md
```

## Vision

Build an intelligent learning platform that adapts to each student's learning style, progress, and knowledge gaps.

## Implemented Starter Features

- FastAPI backend with health and recommendation endpoints
- Explainable recommendation model with weighted scoring
- Student profile-based ranking using:
	- weak topics
	- learning goals
	- preferred format
	- learner level
- **Learning Path Generator** - Creates personalized, multi-phase learning paths:
	- Foundation phase for weak topic reinforcement
	- Development phase for skill advancement
	- Mastery phase for advanced goals
	- Progressive difficulty alignment
	- Milestone-based progression tracking
- **Skill Assessment Engine** - Evaluates learner proficiency from attempts:
	- Topic-level weighted scoring with proficiency bands
	- Overall learner proficiency estimation
	- Automatic strengths and skill gap detection
	- Actionable next-step recommendations
- Architecture documentation for future expansion

## Planned Features

- Student knowledge modeling
- Adaptive quizzes and assessments
- Learning analytics dashboard
- Teacher monitoring tools
- Performance tracking and analytics
- Integration with external learning resources

## Technology Stack

Backend:
- Python
- FastAPI

AI Components:
- Recommendation systems
- Knowledge tracing models
- AI-generated learning content

Frontend (planned):
- React / Next.js

## Quick Start

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the backend from the `backend` folder:

```bash
uvicorn main:app --reload
```

4. Open API docs:

```text
http://127.0.0.1:8000/docs
```

## Example API Request

`POST /api/v1/recommendations`

```json
{
	"student_id": "student-001",
	"weak_topics": ["python", "machine learning"],
	"goals": ["fastapi", "recommendation"],
	"level": "intermediate",
	"preferred_format": "project",
	"top_k": 5
}
```

`POST /api/v1/skill-assessment`

```json
{
	"student_id": "student-001",
	"target_topics": ["python", "machine learning", "fastapi"],
	"attempts": [
		{
			"topic": "python",
			"score": 78,
			"difficulty": "intermediate",
			"time_spent_minutes": 24
		},
		{
			"topic": "machine learning",
			"score": 62,
			"difficulty": "intermediate",
			"time_spent_minutes": 31
		}
	]
}
```

## Roadmap

Phase 1:
Core architecture and adaptive learning engine

Phase 2:
Student progress tracking and recommendation system

Phase 3:
AI-driven learning path generation

Phase 4:
Full learning analytics dashboard

## Contribution

This project welcomes contributors interested in AI, education technology, and open-source development.

## Goal

Build an open-source adaptive learning engine that can be used by educational platforms, researchers, and developers.
