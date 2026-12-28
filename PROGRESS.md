# Progress

## Phase 1 – Foundation, Docker, CI, auth and /brand

- [x] Create repository structure (DECISIONS.md, PROGRESS.md)
- [x] Scaffold FastAPI project with modular layout
- [x] Write Dockerfile for API service
- [x] Write docker‑compose.yml (api, postgres, redis, minio, celery worker)
- [x] Add Alembic configuration and initial migration (users table)
- [x] Implement dev OTP adapter (email) and Google OAuth placeholders
- [x] Implement /brand endpoint and UI stub
- [x] Add GitHub Actions CI workflow (lint, type‑check, test, image scan)
- [x] Add .env.example and .dockerignore
- [x] Basic health and brand APIs verified via curl
- [x] Catalog module with create and list endpoints (in-memory DB)
