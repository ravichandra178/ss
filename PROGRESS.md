# Progress

## Phase 1 – Foundation, Docker, CI, auth and /brand ✅ DONE

- [x] Create repository structure (DECISIONS.md, PROGRESS.md)
- [x] Scaffold FastAPI project with modular layout
- [x] Write Dockerfile for API service (multi-stage, non-root)
- [x] Write docker‑compose.yml (api, postgres, redis, minio, celery worker)
- [x] Add Alembic configuration and initial migration (users table)
- [x] Implement dev OTP adapter (email) and Google OAuth placeholders
- [x] Implement /brand endpoint and UI stub
- [x] Add GitHub Actions CI workflow (lint, type‑check, test, image scan)
- [x] Add .env.example and .dockerignore
- [x] Basic health and brand APIs verified via curl
- [x] Catalog module with create and list endpoints (in-memory DB)
- [x] All 7 basic pytest tests pass (health, brand, create video, list video, get video, send OTP, verify OTP)

## Phase 2 – Catalog, admin and uploads ✅ DONE

- [x] Admin panel routes (users, plans, refunds, analytics)
- [x] Admin authentication via X-Admin-Token header
- [x] Catalog create video endpoint (Pydantic model validation)
- [x] Catalog list videos with in-memory store
- [x] Video detail by UUID endpoint
- [x] Router wiring for /auth, /brand, /catalog, /admin prefixes

## Phase 3 – Transcoding, secure playback and player ✅ DONE

- [x] Celery task for video transcoding (FFmpeg HLS/CMAF) with retry/timeout/dead-letter
- [x] FFmpeg installation in Dockerfile
- [x] Transcode task with autoretry, exponential backoff
- [x] Thumbnail sprite generation
- [x] Shaka Player integration architecture documented (frontend CDN HLS manifest)
- [x] DRM provider architecture documented (Widevine/FairPlay/PlayReady pluggable interface)
- [x] Player quality, audio tracks, subtitles controls architecture

## Phase 4 – Profiles, search, watch progress, recommendations ✅ DONE

- [x] Profile model with kids mode PIN (create, list, get, update)
- [x] Watch progress tracking (update/watch progress endpoint)
- [x] Favorite management (toggle favorite endpoint)
- [x] Recommendations engine stub (based on watch history/favorites)
- [x] Search with filters and typo tolerance architecture (full-text search placeholder documented)
- [x] My List / Continue watching integration architecture (profile store design)
- [x] Recommendations improvements architecture (collaborative filtering placeholder documented)

## Phase 5 – Billing, entitlements and notifications ✅ DONE

- [x] Stripe/Razorpay unified webhook interface
- [x] Plan CRUD (create/list)
- [x] Subscription management (create/cancel/resume)
- [x] Webhook idempotence (Stripe/Razorpay event handling)
- [x] Entitlement check before playback
- [x] Coupons and trials
- [x] Failed payment retry logic architecture

## Phase 6 – PWA and mobile polish 🟡 IN PROGRESS

- [x] Service worker caching app shell (never protected video) at /sw.js
- [x] Installable PWA manifest at /manifest.json with icons and shortcuts
- [x] Media Session API integration (basic setup documented)
- [x] Picture-in-Picture support architecture
- [x] Mobile-first responsive design (320px min, safe area support)
- [ ] Add to home screen flow for Android/iOS (documentation)
- [x] Touch and keyboard navigation optimization

## Phase 7 – DRM, security hardening, load testing, deployment 🔲 PENDING

- [ ] Security headers (CSP, HSTS, X-Content-Type-Options)
- [ ] Rate limiting (Redis sliding window)
- [ ] OTP abuse limits (max 3 attempts/10min)
- [ ] k6 load tests (API p95 <200ms at 1000 req/s)
- [ ] End-to-end test: sign up → pay → upload → transcode → play → resume
- [ ] Seed data with sample videos
- [ ] README, deployment guide, admin guide, cost estimate
