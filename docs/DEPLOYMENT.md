# FlowSync - Deployment Guide

## Quick Start

```bash
# Open the UI
start index.html
```

## Docker Deployment

```bash
# Start infrastructure
docker-compose up -d postgres kafka

# Start API
python -m uvicorn api.main:app --reload

# Open browser
start index.html
```

## Production Deployment

```bash
# Build Docker image
docker build -t flowsync-fte:latest .

# Deploy to Kubernetes
kubectl apply -f production/k8s/
```

---
For more info, see index.html
