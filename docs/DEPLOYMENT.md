# FlowSync Customer Success FTE - Deployment Guide

## Table of Contents
1. [Quick Start](#quick-start)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Kubernetes Deployment](#kubernetes-deployment)
5. [Production Deployment](#production-deployment)
6. [Environment Configuration](#environment-configuration)
7. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Minimum Setup (5 minutes)
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Copy environment file
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# 3. Start API
python -m uvicorn api.main:app --reload

# 4. Open UI
start index.html  # Windows
open index.html   # Mac
xdg-open index.html  # Linux
```

---

## Local Development

### Prerequisites
- Python 3.11+
- Docker Desktop (optional, for database/Kafka)
- Git

### Setup Steps

#### 1. Clone and Install
```bash
# Navigate to project
cd customer-success-fte

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

#### 2. Configure Environment
```bash
# Copy environment template
copy .env.example .env

# Edit .env with your values
# Required: GEMINI_API_KEY
```

#### 3. Initialize Database (Optional)
```bash
# Start PostgreSQL
docker-compose up -d postgres

# Run migrations
python migrations/run_migrations.py
```

#### 4. Start API Server
```bash
# Development mode (auto-reload)
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

#### 5. Verify Installation
```bash
# Health check
curl http://localhost:8000/health

# API documentation
start http://localhost:8000/docs
```

---

## Docker Deployment

### Prerequisites
- Docker Desktop
- Docker Compose

### Start Infrastructure
```bash
# Start all services
docker-compose up -d

# Services started:
# - PostgreSQL (port 5432)
# - Kafka (port 9092)
# - Zookeeper (port 2181)
```

### Check Status
```bash
docker-compose ps
docker-compose logs -f
```

### Run Migrations in Docker
```bash
docker-compose exec api python migrations/run_migrations.py
```

### Stop Services
```bash
docker-compose down

# With volumes (deletes data)
docker-compose down -v
```

---

## Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (minikube, kind, EKS, GKE, AKS)
- kubectl configured
- Docker image built and pushed

### Quick Deploy (Local Cluster)

#### Using Minikube
```bash
# Start minikube
minikube start

# Build image in minikube
eval $(minikube docker-env)
docker build -t flowsync-fte:latest .

# Deploy
.\k8s\deploy.ps1  # Windows
bash k8s/deploy.sh  # Linux/Mac
```

#### Using Kind
```bash
# Create kind cluster
kind create cluster

# Load image
kind load docker-image flowsync-fte:latest

# Deploy
kubectl apply -f k8s/
```

### Production Deploy (Cloud)

#### 1. Build and Push Image
```bash
# Build
docker build -t your-registry/flowsync-fte:latest .

# Push
docker push your-registry/flowsync-fte:latest
```

#### 2. Update Image in Manifests
```yaml
# k8s/20-api-deployment.yaml
spec:
  containers:
    - name: api
      image: your-registry/flowsync-fte:latest
```

#### 3. Create Secrets
```bash
# Create from .env.secrets file
kubectl create secret generic flowsync-fte-secrets \
  --from-env-file=.env.secrets \
  -n flowsync-fte
```

#### 4. Apply Manifests
```bash
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml
kubectl apply -f k8s/02-secret.yaml
kubectl apply -f k8s/10-postgres.yaml
kubectl apply -f k8s/11-kafka.yaml
kubectl apply -f k8s/12-zookeeper.yaml
kubectl apply -f k8s/20-api-deployment.yaml
kubectl apply -f k8s/21-ingress.yaml
kubectl apply -f k8s/30-monitoring.yaml
```

#### 5. Verify Deployment
```bash
kubectl get pods -n flowsync-fte
kubectl get services -n flowsync-fte
kubectl get ingress -n flowsync-fte
```

---

## Production Deployment

### Environment Variables for Production

```bash
# .env.production
# AI Configuration
GEMINI_API_KEY=prod-key-here
GEMINI_MODEL=gemini-2.0-flash

# Database (Production PostgreSQL)
DATABASE_URL=postgresql://user:password@prod-db:5432/fte_db

# Kafka (Production Cluster)
KAFKA_BROKER=prod-kafka:9092
ENABLE_KAFKA=true

# Security
SECRET_KEY=super-secret-production-key
API_DEBUG=false

# Logging
LOG_LEVEL=WARNING
```

### Production Checklist

- [ ] Update all API keys
- [ ] Configure production database
- [ ] Set up SSL/TLS certificates
- [ ] Configure ingress controller
- [ ] Set up monitoring (Prometheus/Grafana)
- [ ] Configure log aggregation
- [ ] Set up backups
- [ ] Configure autoscaling
- [ ] Security audit
- [ ] Load testing

### SSL/TLS Configuration

```yaml
# k8s/21-ingress.yaml - Update with your certificate
metadata:
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
    - hosts:
        - api.flowsync.io
      secretName: flowsync-fte-tls
```

---

## Environment Configuration

### Development (.env)
```bash
GEMINI_API_KEY=dev-key
DATABASE_URL=postgresql://fte_user:changeme@localhost:5432/fte_db
KAFKA_BROKER=localhost:9092
ENABLE_KAFKA=false
API_DEBUG=true
LOG_LEVEL=DEBUG
```

### Staging (.env.staging)
```bash
GEMINI_API_KEY=staging-key
DATABASE_URL=postgresql://fte_user:staging-pass@staging-db:5432/fte_db
KAFKA_BROKER=staging-kafka:9092
ENABLE_KAFKA=true
API_DEBUG=false
LOG_LEVEL=INFO
```

### Production (.env.production)
```bash
GEMINI_API_KEY=prod-key
DATABASE_URL=postgresql://fte_user:prod-pass@prod-db:5432/fte_db
KAFKA_BROKER=prod-kafka:9092
ENABLE_KAFKA=true
API_DEBUG=false
LOG_LEVEL=WARNING
```

---

## Troubleshooting

### API Won't Start
```bash
# Check logs
docker-compose logs api

# Check dependencies
pip install -r requirements.txt

# Test database connection
python -c "from src.db.connection import init_db; init_db()"
```

### Database Connection Failed
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Test connection
docker-compose exec postgres psql -U fte_user -d fte_db -c "SELECT 1"

# Recreate database
docker-compose down -v
docker-compose up -d postgres
python migrations/run_migrations.py
```

### Kafka Issues
```bash
# Check Kafka status
docker-compose ps kafka

# View Kafka logs
docker-compose logs kafka

# Restart Kafka
docker-compose restart kafka
```

### Kubernetes Issues
```bash
# Check pod status
kubectl get pods -n flowsync-fte

# Describe failing pod
kubectl describe pod <pod-name> -n flowsync-fte

# View logs
kubectl logs <pod-name> -n flowsync-fte

# Check events
kubectl get events -n flowsync-fte --sort-by='.lastTimestamp'
```

### Performance Issues
```bash
# Run load tests
locust -f tests/load/locustfile.py --host=http://localhost:8000

# Check database queries
# Enable query logging in .env: DB_ECHO=true

# Scale API pods
kubectl scale deployment flowsync-fte-api --replicas=5 -n flowsync-fte
```

---

## Monitoring and Observability

### Health Checks
```bash
# API health
curl http://localhost:8000/health

# Database health (when implemented)
curl http://localhost:8000/health/db

# Stats endpoint
curl http://localhost:8000/api/stats
```

### Prometheus Metrics
```bash
# Metrics endpoint (when enabled)
curl http://localhost:8000/metrics
```

### Grafana Dashboard
Import the dashboard configuration from `k8s/30-monitoring.yaml`.

---

## Backup and Recovery

### Database Backup
```bash
# PostgreSQL backup
docker-compose exec postgres pg_dump -U fte_user fte_db > backup.sql

# Restore
docker-compose exec -T postgres psql -U fte_user fte_db < backup.sql
```

### Kubernetes Backup
```bash
# Backup all resources
kubectl get all -n flowsync-fte -o yaml > backup.yaml

# Restore
kubectl apply -f backup.yaml
```

---

## Security Best Practices

1. **Never commit secrets** - Use `.env` files and Kubernetes secrets
2. **Rotate API keys** regularly
3. **Use HTTPS** in production
4. **Enable authentication** for admin endpoints
5. **Review audit logs** in `audit_logs` table
6. **Limit network access** with Kubernetes NetworkPolicies
7. **Scan images** for vulnerabilities

---

## Support

For issues and questions:
- Check logs: `docker-compose logs -f` or `kubectl logs`
- Review documentation: `docs/` folder
- API docs: `http://localhost:8000/docs`

---

Built with ❤️ by Fatima Nazeer
