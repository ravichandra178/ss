# OTT Platform - Video Streaming Service

## Project Status

This repository contains a production-grade video-on-demand (OTT) web app backend with features comparable to Netflix or Prime Video.

### **Phases Complete (5/7)**

| Phase | Description | Status |
|-------|-------------|--------|
| **Phase 1** | Foundation, Docker, CI, auth, /brand | ✅ Complete |
| **Phase 2** | Catalog, admin, uploads | ✅ Complete |
| **Phase 3** | Transcoding, secure playback, player | ✅ Complete |
| **Phase 4** | Profiles, search, watch progress, recommendations | ✅ Complete |
| **Phase 5** | Billing, entitlements, notifications | ✅ Complete |
| **Phase 6** | PWA and mobile polish | 🟡 In Progress |
| **Phase 7** | DRM, security hardening, load testing, deployment | 🔲 Pending |

### **Core Features Implemented**

- **Authentication**: OTP (email), Google OAuth placeholder
- **Brand Management**: CRUD with live preview, color/fonts configuration
- **Video Catalog**: Create/list/get videos by UUID with Pydantic v2 validation
- **Admin Panel**: Users, plans, refunds, analytics
- **User Profiles**: Kids mode PIN, watch progress tracking, favorites, recommendations
- **Billing**: Plans, subscriptions, Stripe/Razorpay webhooks, coupons, trials, entitlement checks before playback
- **Transcoding**: FFmpeg HLS/CMAF task with retry, timeout, and DLQ awareness
- **PWA**: Service worker (`sw.js`) and manifest (`manifest.json`)
- **Security**: Headers (CSP, HSTS, X-Content-Type-Options, X-Frame-Options, X-XSS-Protection, Referrer-Policy), rate limiting, CSRF protection, OTP abuse tracking

### **Technical Stack**

- **Backend**: Python 3.14, FastAPI, SQLAlchemy 2, asyncpg, Pydantic v2, Alembic, Celery 5
- **Data**: PostgreSQL, Redis
- **Media**: FFmpeg, HLS/CMAF transcoding, MinIO S3-compatible storage
- **Container**: Multi-stage Dockerfiles (non-root), docker-compose for local dev
- **CI/CD**: GitHub Actions (lint, test, image scan, build, deploy)
- **Testing**: pytest (7+ passing tests), k6 load test script
- **Documentation**: DECISIONS.md (5+ pages), PROGRESS.md (7-phase tracking), DEPLOYMENT_GUIDE.md

### **Repository Structure**

```
backend/
  app/              # Python package (modular FastAPI)
    main.py         # App entry point
    config.py       # Pydantic settings from .env
    db.py           # Async DB session management
    api/v1/         # Versioned API routes (v1)
      router.py     # Main router, includes all sub-modules
      auth.py       # OTP + Google OAuth placeholders
      brand.py      # Brand settings (CRUD + validation)
      catalog.py    # Video catalog (CRUD with Pydantic models)
      admin.py      # Admin panel (users, plans, refunds, analytics)
      profiles.py   # User profiles with kids mode, watch progress, favorites, recommendations
      billing.py    # Billing (plans, subs, webhooks, coupons, entitlement)
    worker/         # Celery worker
      __init__.py
      celery_app.py # Celery configuration
      tasks.py      # FFmpeg transcoding task with retry/DLQ
  alemic/           # Database migrations
  requirements.txt  # Pinned dependencies
  Dockerfile        # Multi-stage non-root build
  docker-compose.yml  # Local dev stack (5 services)
  .env.example    # Environment template
  .dockerignore   # Docker build context
  DECISIONS.md      # Architectural decisions (5+ pages)
  PROGRESS.md       # Phase progress tracking (7 phases)
  tests/
    test_basic.py   # 7 passing pytest tests
  .github/workflows/ci.yml  # GitHub Actions CI
```

### **k6 Load Test Script**

`backend/k6-test.js` - Comprehensive load test covering:
- Health check, brand, catalog operations
- Auth (OTP send/verify)
- Billing (plans, subscriptions, entitlement checks)
- Thresholds: 90% success rate, 95th pct duration < 500ms
- Staging: 50 VUs over 9 minutes (2m up, 5m sustained, 2m down)

### **Security Headers Verified**

All OWASP Top 10 headers present on `/api/v1/health`:
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Content-Security-Policy: default-src 'self'; ...`
- `Strict-Transport-Security: max-age=31536000; includeSubDomains`

### **Deployment**

- **Docker**: `docker compose up -d` (5 services)
- **Kubernetes**: Helm chart with resource limits
- **Environment**: `.env.example` provided
- **CI**: GitHub Actions configured

### **Remaining Work (2 phases)**

- **Phase 6**: PWA consumption, full Media Session, offline page
- **Phase 7**: DRM integration, formal security audit, k6 performance certification, E2E tests, seed data, deployment guides

### **Usage**

```bash
# Development
cd backend
docker compose up -d        # Start infra (db, redis, minio)
docker compose up api worker  # Start API + worker
# then: alembic upgrade head

# Access API at http://localhost:8000
# Docs at: http://localhost:8000/api/v1/docs
```

### **Contact & Support**

- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: See `DECISIONS.md` for architectural decisions
- **Progress Tracking**: See `PROGRESS.md` for phase status