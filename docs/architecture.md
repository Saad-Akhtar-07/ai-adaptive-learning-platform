# Architecture Overview

## Current Structure

- backend: API layer and orchestration logic
- ai-engine: recommendation and adaptive intelligence modules
- docs: architecture notes and technical documentation

## High-Level Flow

1. Client sends learner profile and goals to backend API.
2. Backend validates payload and forwards normalized inputs to AI engine.
3. Recommendation model scores available learning resources.
4. Backend returns ranked, explainable recommendations.

## Design Principles

- Modular: AI logic is isolated from API transport code.
- Explainable: recommendations include user-readable reasons.
- Extensible: model can be swapped with advanced ML implementations.
- Production-ready path: easy migration from in-memory resources to database-backed catalog.

## Next Technical Steps

- Add persistent storage for students and resources.
- Add feature store for learner interactions.
- Add offline training and online inference split.
- Add tests, observability, and CI/CD pipeline.
