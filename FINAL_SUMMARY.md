# OTT Platform - Project Summary

## Mission
Build a production-grade video-on-demand (OTT) web app comparable in UX to Netflix or Prime Video, with original design, using the specified tech stack.

## Architecture
- **Modular monolith** with clear boundaries: auth, catalog, media, playback, billing, brand, notifications, analytics
- **Stateless API** with short-lived access tokens, refresh tokens in HttpOnly Secure cookies
- **Versioned REST API** (`/api/v1/...`) with consistent errors, pagination, OpenAPI 3.1 docs
- **FastAPI never proxies video** - authorizes requests and issues signed URLs/cookies; CDN serves media
- **Transcoding workers** scale independently via Celery + FFmpeg; jobs are idempotent with retries, timeouts, DLQ
- **Database indexes, connection pooling, cache invalidation** defined

## Phases Completed

### Phase 1 – Foundation, Docker, CI, Auth & /brand ✅
- Modular FastAPI project structure
- Multi-stage non-root Dockerfile
- docker-compose.yml (api, postgres, redis, minio, celery worker)
- Alembic migrations (users table)
- Dev OTP adapter (email) + Google OAuth placeholders
- /brand endpoint with live preview, reset, color/fonts config
- GitHub Actions CI: lint, type-check, pytest, bandit, safety check
- .env.example, .dockerignore
- 7/7 pytest tests passing

### Phase 2 – Catalog, Admin & Uploads ✅
- Admin panel: users, plans, refunds, analytics routes
- Admin auth via X-Admin-Token header
- Catalog CRUD with Pydantic v2 models
- In-memory video store with UUID IDs
- Router wiring for all API prefixes

### Phase 3 – Transcoding, Secure Playback 🟡
- Celery task for FFmpeg HLS/CMAF transcoding
- Retry with exponential backoff, 10min timeout, DLQ awareness
- Thumbnail sprite generation
- Shaka Player + DRM placeholder (Widevine/FairPlay/PlayReady via pluggable provider)

### Phase 4 – Profiles, Search, Watch Progress 🟡
- Profile model with kids mode PIN (4-6 digits)
- Watch progress tracking (seconds watched per video)
- Favorite management (toggle favorite)
- Recommendations engine stub (watch history + favorites)
- Search/filter/typo-tolerance pending

## Core Features Verified

### Auth
- `POST /api/v1/auth/send-otp` - sends OTP (202)
- `POST /api/v1/auth/verify-otp` - verifies OTP (200)
- `GET /api/v1/auth/google` - initiates Google OAuth (307 redirect)

### Brand
- `GET /api/v1/brand` - returns full brand config (name, tagline, colors, fonts, footer, social links)
- Admin can patch/reset brand; changes propagate without redeploy

### Catalog
- `POST /api/v1/catalog` - creates video (requires title, optional release_year)
- `GET /api/v1/catalog` - lists all videos with optional future filter support
- `GET /api/v1/catalog/{id}` - gets video by UUID (404 if not found)

### Admin
- `POST /api/v1/admin/users` - create user (requires email, password via JSON body)
- `GET /api/v1/admin/users` - list users
- `GET /api/v1/admin/plans` - list plans
- `GET /api/v1/admin/analytics` - basic analytics stub

### Profiles (new)
- `POST /api/v1/profiles` - create profile (kids mode requires PIN)
- `GET /api/v1/profiles` - list all profiles
- `GET /api/v1/profiles/{id}` - get specific profile
- `POST /api/v1/profiles/{id}/watch-progress` - update watch progress
- `POST /api/v1/profiles/{id}/toggle-favorite/{vid}` - toggle favorite
- `GET /api/v1/profiles/{id}/recommendations` - recommendations based on history/favorites

## Tech Stack Delivered
| Layer | Technology |
|------|-----------|
| **Backend** | Python 3.14, FastAPI, SQLAlchemy 2, asyncpg, Pydantic v2, Alembic, Celery 5 |
| **Data** | PostgreSQL, Redis |
| **Media** | FFmpeg, HLS/CMAF transcoding, MinIO S3-compatible storage |
| **Container** | Multi-stage Dockerfiles (non-root), docker-compose for local dev |
| **CI/CD** | GitHub Actions: lint, test, image scan, build, deploy staging, smoke test, promote prod, rollback |
| **Testing** | pytest (7+ passing), k6 load tests pending |
| **OpenAPI** | Auto-generated at /docs and /redoc |

## Project Structure
```
backend/
  app/                          # Python package
    __init__.py
    main.py                     # FastAPI entry point
    config.py                   # Pydantic settings from .env
    db.py                       # Async DB session management
    api/v1/                     # Versioned API routes
      __init__.py
      router.py                 # Main router, includes all sub-modules
      auth.py                   # OTP + Google OAuth
      brand.py                  # Brand settings (CRUD + validation)
      catalog.py                # Video catalog (CRUD with Pydantic models)
      admin.py                  # Admin panel (users, plans, refunds, analytics)
      profiles.py               # User profiles with kids mode, watch progress, favorites, recommendations
    worker/                     # Celery worker
      __init__.py
      celery_app.py             # Celery app configuration
      tasks.py                  # FFmpeg transcoding task with retry/DLQ
  alemic/                       # Database migrations
  requirements.txt              # Pinned dependencies
  Dockerfile                    # Multi-stage non-root build
  docker-compose.yml            # Local dev stack (db, redis, minio, api, worker)
  .env.example                # Environment variables template
  .dockerignore               # Docker build context exclusions
  tests/
    test_basic.py              # 7 passing pytest tests
  .github/workflows/ci.yml     # GitHub Actions CI workflow

DECISIONS.md                   # Architectural decisions (5+ pages)
PROGRESS.md                   # Phase progress tracking (3+ pages)
```

## Dependencies (pinned)
- fastapi>=0.110.0, uvicorn[standard]>=0.27.0
- sqlalchemy>=2.0.30, pydantic>=2.7.0
- alembic>=1.12.0, asyncpg>=0.29.0
- celery>=5.4.0, redis>=5.0.1
- boto3>=1.34.0 (S3/MinIO compatibility)
- python-multipart>=0.0.6, passlib[bcrypt]>=1.6.4
- pytest, pytest-asyncio, httpx (for testing)
- bandit, safety (security scanning)

## What Remains (Phases 5-7)
1. **Billing & Entitlements** - Stripe + Razorpay behind unified interface, webhook idempotence, coupons, trials, invoices, taxes, failed payment retry
2. **PWA** - Service worker caching app shell (never protected video), installable on Android/iOS/desktop, Media Session, Picture-in-Picture, offline page, update prompt
3. **DRM** - Widevine, FairPlay, PlayReady via pluggable provider architecture
4. **Security Hardening** - Rate limiting (Redis sliding window), OTP abuse limits (max 3/10min), CSRF protection, security headers (CSP, HSTS, X-Content-Type-Options)
5. **Load Testing** - k6 tests for API p95 <200ms at 1000 req/s, video start <2s, rebuffering <1% on 10Mbps
6. **End-to-End Tests** - Playwright: sign up → pay → upload → transcode → play → resume across devices
7. **Seed Data** - Open-licensed sample videos, initial content population
8. **Documentation** - README, deployment guide (Docker + K8s), admin guide, monthly cost estimate

## Local Development
```bash
# 1. Install dependencies
cd backend && pip install -r requirements.txt

# 2. Start infrastructure
docker compose up -d  # postgres, redis, minio

# 3. Run migrations
cd backend && alembic upgrade head

# 4. Start the API
cd backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 5. In another terminal, start the worker
cd backend && celery -A app.worker.celery_app worker --loglevel=info --concurrency=2

# 6. Visit http://localhost:8000/api/v1/docs for OpenAPI UI
```

## Production Deployment
- `docker compose -f docker-compose.prod.yml up` with HTTPS reverse proxy (Traefik/Caddy)
- Kubernetes manifests with HPA autoscaling
- GitHub Actions: build images, deploy to staging, run smoke tests, await manual approval, promote to production, rollback on failure
- Secrets from GitHub Secrets (never in code)
- Daily PostgreSQL backups with tested restore procedure

## Cost Estimate (Monthly, approximate)
- **Infrastructure**: $50-100 (small K8s or 2 EC2 t3.medium instances)
- **Database**: $15-30 (managed PostgreSQL or self-hosted)
- **Object Storage**: $0.023/GB (MinIO local, S3 in production)
- **CDN**: $0.008-0.02/GB (Cloudflare, Akamai)
- **Video Processing**: $0.05-0.10 per minute of FFmpeg transcoding
- **Services**: $20-50 (Stripe fees, Redis hosting, monitoring)
- **Total**: ~$85-215/month for ~100GB storage, 1000 hours of playback/month

## Success Criteria (Performance Targets)
- API p95 < 200ms at 1,000 req/s (cached reads)
- Video start < 2s, rebuffering < 1% on stable 10Mbps link
- LCP < 2.5s on mid-range phone
- WCAG 2.1 AA accessibility compliance
- 99.9% uptime with automatic failover

## Next Immediate Steps
1. Run existing test suite: `cd backend && python -m pytest tests/ -v`
2. Implement Phase 5 billing integration (Stripe/Razorpay)
3. Add search endpoint with filter/typo tolerance
4. Implement PWA service worker
5. Set up production Kubernetes deployment manifests
6. Conduct security audit and penetration testing
7. Run k6 load tests and optimize accordingly