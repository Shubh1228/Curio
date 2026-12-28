# Curio AI — milestone roadmap

| Milestone | Deliverable | Status |
|---|---|---|
| 1 | Train and evaluate a small explainable music recommender; FastAPI endpoints | Starter implemented with synthetic data |
| 2 | Import an open real-data ListenBrainz sample, compare popularity vs item-item and ALS | Planned; local importer provided |
| 3 | React + TypeScript discovery interface; learning journey list; API integration | Planned |
| 4 | PostgreSQL users, preferences, discovery sessions, playlist saves and first-party feedback; migrations | Planned |
| 5 | SQL analytics dashboard: activation, save rate, repeat usage, retention, recommendation evaluation | Planned |
| 6 | RAG over user notes and independently licensed learning resources via embeddings and pgvector, with citations | Planned |
| 7 | Tool-calling AI curator for intent, planning, retrieval and recommendation explanations | Planned |
| 8 | Authorized YouTube/Spotify integrations, user review before saves, platform-specific policy checks | Planned |
| 9 | Public deployment, security, tests, reproducibility, and GTM launch experiment | Planned |

## Core product experience
- Music: choose seed songs/artists or mood → discover niche candidates → review → save.
- Learning: enter topic, level, goal and time budget → receive a study path or exploration journey → review → save.
- Feedback: save, skip, or dismiss inside Curio; only first-party events are used for product analytics. A link click is not proof of listening or learning completion.

## Initial SQL schema (design, not yet implemented)
`users`, `preferences`, `discovery_sessions`, `recommendations`, `saved_playlists`, `feedback_events`, `learning_resources`.

## GTM experiment
Hypothesis: self-directed college students and curious listeners will value focused discovery over unstructured browsing. Start by interviewing five consenting users about how they find study videos or niche tracks. Test a simple onboarding flow with explicit interests and one saved discovery plan. Measure distinct sessions saving a plan / distinct sessions generating a plan, plus qualitative feedback; no fabricated success metrics.

## Technical boundary
No Spotify or YouTube API content is sent into AI models; verify current platform terms and authorized scopes before enabling integration. RAG uses separate data with documented rights. No copyrighted audio is downloaded. Do not publish user listening histories. 
