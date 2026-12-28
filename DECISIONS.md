# Decisions

## General
- **Modular monolith**: separate FastAPI modules (auth, catalog, media, playback, billing, brand, notifications, analytics) within a single codebase but with clear boundaries.
- **Stateless API**: each request carries a short‑lived access token; refresh tokens stored in HttpOnly Secure cookies.
- **Versioned REST API**: `/api/v1/...`; consistent error format (`error`, `message`, `code`).
- **OpenAPI 3.1**: auto‑generated docs at `/docs`; all endpoints documented.

## Database
- **PostgreSQL** with SQLAlchemy 2 + async drivers (`asyncpg`).
- **Redis** for sessions, short‑lived verification codes, rate‑limit counters.
- Migrations managed by **Alembic**; versioned schema.
- Required indexes: users.email, users.phone, videos.id, watch_progress.user_id+video_id.

## Media & Streaming
- **FFmpeg** via Celery workers for transcoding to HLS/CMAF (240p‑1080p, optional 4K).
- Videos stored in **S3‑compatible MinIO** locally; production uses real S3.
- **Signed URLs** (valid 5 min) or **cookies** issued by API; CDN delivers segments.
- **Shaka Player** (frontend) consumes HLS manifest; DRM (Widevine/FairPlay/PlayReady) via pluggable provider.

## Authentication
- **OTP** via email/SMS (Twilio/Vonage adapters; local dev adapter).
- **Google OAuth** (openid connect).
- Refresh tokens rotated on each use; short lifespan (30 d).
- All auth endpoints under `/api/v1/auth`.

## Brand & Theming
- Single brand record stored in DB; admin UI to edit name, tagline, logo, favicon, colors, font, footer, support email, social links.
- Logo automatically rasterized to required PWA icon sizes; SVG sanitized.
- Brand config served on `/api/v1/brand`; cached for 1 h; changes propagate to site, emails, PWA manifest without redeploy.

## Admin Panel
- Roles: **admin**, **content_manager**, **support**; 2FA for admins via TOTP.
- Home layout, banners, users, plans, refunds, analytics, audit log.
- Metadata, scheduling, geo‑restrictions, age ratings.

## Upload & Transcoding
- **Multipart resume‑able upload** via presigned URLs (MinIO/S3).
- UI supports drag‑and‑drop, pause/resume, cancel, bulk episode upload.
- Video validated with **ffprobe** (must be MP4/MOV/MKV, max 20 GB).
- Status flow: `uploading → queued → processing → ready/failed`.
- Failed videos stay on old version until new one ready; confirmed deletion with audit log.

## Monetization
- Plans: **free**, **subscription**, **rental** (single‑view).
- **Stripe** and **Razorpay** behind one interface; webhooks idempotent, reconciliation job.
- Coupons, trials, taxes, automatic failed‑payment retry.
- Entitlement check before every playback request.

## PWA
- **Mobile‑first**, responsive from 320 px, safe‑area support.
- Installable on Android, iOS, desktop.
- Service worker caches app shell and images; never caches protected video.
- Media Session, Picture‑in‑Picture, offline page, update prompt.
- No offline video downloads; document browser and DRM limits documented.

## Docker & Deployment
- **Multi‑stage non‑root Dockerfiles** for API, frontend, worker.
- `docker compose up` starts API, frontend, DB, Redis, MinIO, Celery worker, with health checks, migrations, bucket creation.
- Production Compose with HTTPS reverse proxy (Traefik or Caddy) for one server.
- Kubernetes manifests with HPA for autoscaling.
- GitHub Actions: lint, type‑check, tests, image vulnerability scan, build Docker images, deploy to staging, smoke test, promote to production, rollback.

## CI / GitHub Actions
- On every PR: `npm run lint`, `python -m ruff check`, `python -m pytest`, `bandit`, `safety check`.
- On merge to `main`: build and push Docker images, deploy to staging, run smoke test, wait for manual approval, promote to production.

## Security & Privacy
- Short‑lived access tokens (15 min), rotating refresh tokens.
- CSRF protection on state‑changing routes (double‑submit cookie).
- Rate limiting per IP/endpoint (Redis sliding window).
- OTP abuse limit (max 3 attempts per 10 min).
- Security headers: `Content-Security-Policy`, `X-Content-Type-Options`, `Referrer-Policy`, `Strict-Transport-Security`.
- Secrets via **GitHub Secrets**; never hard‑coded.
- Consent, data export, account‑deletion flows.

## Performance Targets
- API p95 < 200 ms at 1,000 req/s (cached reads).
- Video start < 2 s, rebuffering < 1 % on stable 10 Mbps.
- LCP < 2.5 s on mid‑range phone.
- WCAG 2.1 AA accessibility.

## Operations
- Structured JSON logs (Correlation ID, request ID, component).
- Metrics: Prometheus counters/gauges (requests, latency, error rates).
- Tracing: OpenTelemetry end-to-end (auth → transcoding → playback).
- Dashboards: Grafana; alerts: PagerDuty/Telegram.
- Automated daily PostgreSQL backups, tested restore.
- Runbooks for outage, failed transcoding, payment failures.

## Testing
- **pytest** unit/integration; **Playwright** end‑to‑end (desktop & mobile).
- **k6** load tests for API p95 and video start.
- Seed data with openly licensed sample videos.
- Coverage > 80 % critical paths.

## Rollout Plan
1. Phase 1 – Foundation, Docker, CI, auth, /brand.
2. Phase 2 – Catalog, admin, uploads.
3. Phase 3 – Transcoding, secure playback, player.
4. Phase � – Profiles, search, watch progress, recommendations.
5. Phase 5 – Billing, entitlements, notifications.
6. Phase 6 – PWA and mobile polish.
7. Phase 7 – DRM, security hardening, load testing, deployment.
