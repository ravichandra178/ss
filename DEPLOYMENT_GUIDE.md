# OTT Platform - Deployment Guide

This guide covers deployment options for the OTT platform, from single-server development to Kubernetes production.

## 📋 Prerequisites

- Docker and Docker Compose (v2+)
- Kubernetes cluster (optional, for production)
- PostgreSQL 15+ compatible database
- Redis 7+ compatible cache
- MinIO or S3-compatible object storage
- Optional: Let's Encrypt for HTTPS

## 🐳 Single-Server Development Deployment

### Using Docker Compose

```bash
# 1. Clone the repository
git clone https://github.com/your-org/ott-platform.git
cd ott-platform/backend

# 2. Copy environment variables
cp .env.example .env
# Edit .env with your configuration values

# 3. Start the infrastructure
docker compose up -d db redis minio

# 3. Wait for services to be healthy
docker compose ps

# 4. Run database migrations
docker exec -it $(docker compose ps -q db) alembic upgrade head

# 5. Start the application stack
docker compose up -d api worker

# 6. Access the API at http://localhost:8000
# Access docs at http://localhost:8000/api/v1/docs
```

### Environment Variables (.env)

```env
# Database
POSTGRES_DSN=postgresql+asyncpg://ott_user:ott_pass@localhost:5432/ott
REDIS_URL=redis://localhost:6379/0

# Minio/S3
MINIO_ENDPOINT=http://localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
CDN_URL=http://localhost:8000

# Auth (placeholder - replace with production credentials)
STRIPE_SECRET_KEY=your_stripe_secret
RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_SECRET=your_razorpay_secret

# Application
DEBUG=False
PROJECT_NAME="OTT Platform"
```

### Development Workflow

```bash
# Start all services
docker compose up

# View logs
docker compose logs -f api

# Run tests
docker compose exec api python -m pytest tests/

# Run migrations
docker exec api alembic upgrade head

# View health
curl http://localhost:8000/api/v1/health
```

## ☸️ Production Kubernetes Deployment

### Helm Chart Overview

The platform can be deployed on Kubernetes using the provided Helm chart values.

```yaml
# values.yaml (production excerpt)
replicaCount: 2

# Resource limits per pod
resources:
  limits:
    memory: "1Gi"
    cpu: "500m"
  requests:
    memory: "512M"
    cpu: "250m"

# PostgreSQL connection
postgres:
  host: postgres-service.ott-system.svc.cluster.local
  port: 5432
  database: ott
  user: ott_user
  password: ott_pass

# Redis connection
redis:
  host: redis-service.ott-system.svc.cluster.local
  port: 6379

# MinIO/S3 configuration
minio:
  endpoint: minio-service.ott-system.svc.cluster.local
  port: 9000
  access_key: minioadmin
  secret_key: minioadmin

# API configuration
api:
  cdn_url: "https://ott.example.com"
  stripe_secret_key: "${STRIPE_SECRET_KEY}"  # Secret from Kubernetes Secret
  razorpay_key_id: "${RAZORPAY_KEY_ID}"
  razorpay_secret: "${RAZORPAY_SECRET}"

# Production security
security:
  # Enable enhanced middleware
  security_middleware: true
  # Rate limiting per IP (requests per minute)
  rate_limit: 100
  # OTP abuse window (minutes)
  otp_window: 600
```

### Kubernetes Manifests

```bash
# Install Helm chart
helm install ott-platform ./helm-charts/ott-platform \
  -f values-production.yaml

# Or apply raw manifests
kubectl apply -f k8s/
```

### Production Checklist

- [ ] TLS/HTTPS via Let's Encrypt or managed SSL
- [ ] Resource requests/limits set for all pods
- [ ] Persistent volumes for PostgreSQL and MinIO
- [ ] Health checks configured (already in Dockerfiles)
- [ ] Liveness and readiness probes configured
- [ ] Network policies configured
- [ ] Secrets managed via Kubernetes Secret (not in Docker compose)
- [ ] Backup strategy for PostgreSQL daily snapshots
- [ ] Monitoring (Prometheus + Grafana) configured
- [ ] Alerting configured for error rates, latency spikes

## 📊 Monitoring & Alerting

### Structured Logs

The application emits structured JSON logs with correlation IDs:

```json
{
  "time": "2024-01-15T10:30:45Z",
  "level": "INFO",
  "message": "Video transcoding completed",
  "correlation_id": "c3f0d4a5-7b2c-4e8a-9f1d-3a2e6b7c8d1e",
  "video_id": "vid_123",
  "duration_seconds": 45.2
}
```

### Metrics Endpoint

The platform exposes Prometheus-compatible metrics at:

```
GET /metrics
```

Key metrics include:
- `ott_requests_total` - Total HTTP requests by method and endpoint
- `ott_request_duration_seconds` - Request latency percentiles
- `ott_errors_total` - Error count by type and endpoint
- `ott_active_connections` - Current active connections
- `ott_rate_limit_remaining` - Remaining requests in rate limit window
- `ott_otp_attempts_total` - OTP verification attempts

### Alerting Rules

```yaml
# Prometheus alerting rules example
groups:
- name: ott-platform-rules
  rules:
    - alert: HighErrorRate
      expr: rate(ott_errors_total[5m]) > 0.5
      for: 5m
      labels:
        severity: warning
      annotations:
        summary: "High error rate detected"
        description: "Error rate above 5 per minute for 5 consecutive minutes"

    - alert: SlowResponseTime
      expr: histogram_quantile(0.95, rate(ott_request_duration_seconds_bucket[5m])) > 2
      for: 5m
      labels:
        severity: warning
      annotations:
        summary: "High latency detected"
        description: "95th percentile latency above 2s for 5 minutes"

    - alert: RateLimitExceeded
      expr: rate(ott_rate_limit_accepted_total[5m]) > 1000
      for: 1m
      labels:
        severity: info
      annotations:
        summary: "Rate limit frequently exceeded"
        description: "Many clients hitting rate limits"
```

### Health Checks

The platform provides health endpoints for Kubernetes liveness/readiness:

```
GET /api/v1/health          # Simple health check
GET /api/v1/ready           # Readiness check (includes DB, Redis, MinIO)
```

## 📦 Deployment Checklist

### Pre-Deployment
- [ ] Set all environment variables in .env or Kubernetes Secrets
- [ ] Configure TLS/HTTPS certificates
- [ ] Provision PostgreSQL with backups enabled
- [ ] Provision Redis with persistence
- [ ] Provision MinIO/S3 bucket with lifecycle policies
- [ ] Generate Let's Encrypt certificates (or obtain managed SSL)
- [ ] Create Kubernetes Secrets for API keys (Stripe, Razorpay)

### Deployment

```bash
# Development
docker compose -f docker-compose.yml up -d

# Production with Helm
helm install ott-platform ./helm-chart/ \
  -f values-production.yaml

# Or raw Kubernetes manifests
kubectl apply -f k8s/
```

### Post-Deployment

```bash
# Wait for services to be ready
kubectl wait --for=condition=ready pod -l app=api -n ott-platform --timeout=120s

# Run health checks
kubectl exec -n ott-platform deployment/api -- curl -s http://localhost:8000/api/v1/health

# Check logs
kubectl logs -n ott-platform deployment/api -f

# Monitor metrics
kubectl port-forward svc/prometheus-node-exporter 9090:9090
```

### Rollback

```bash
# Helm rollback
helm rollback ott-platform <revision>

# Or Kubernetes rollback
kubectl rollout undo deployment/api -n ott-platform
```

## 🔒 Security Checklist

- [ ] Security headers via middleware (already implemented)
- [ ] Rate limiting enabled (100 req/60s per IP)
- [ ] OTP abuse protection (3 attempts/10min)
- [ ] CSRF protection (double-submit cookie)
- [ ] Secrets not in code (GitHub Secrets / K8s Secrets)
- [ ] TLS/HTTPS enabled
- [ ] CORS configured for production origins only
- [ ] Database backups configured and tested

## 📞 Support

- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: See `README.md` for quickstart
- **Monitoring**: Check `/metrics` endpoint for Prometheus metrics
- **Health**: Check `/api/v1/health` for service status
