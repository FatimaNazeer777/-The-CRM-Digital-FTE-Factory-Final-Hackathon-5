# FlowSync Customer Success FTE - Kubernetes Deployment Guide

## Prerequisites

- Kubernetes cluster 1.25+ (EKS, GKE, AKS, or on-prem)
- kubectl configured for your cluster
- Helm 3.x (optional, for Helm deployment)
- External PostgreSQL database (or enable postgresql.enabled in values.yaml)
- External Kafka cluster (or enable kafka.enabled in values.yaml)
- Gemini API key from Google AI Studio

## Quick Start (Raw YAML)

```bash
# 1. Create namespace and apply all manifests
kubectl apply -f production/k8s/namespace.yaml
kubectl apply -f production/k8s/configmap.yaml
kubectl apply -f production/k8s/secret.yaml
kubectl apply -f production/k8s/rbac.yaml
kubectl apply -f production/k8s/deployment-api.yaml
kubectl apply -f production/k8s/deployment-worker.yaml
kubectl apply -f production/k8s/hpa.yaml
kubectl apply -f production/k8s/pdb-network.yaml

# Or use Kustomize
kubectl apply -k production/k8s/

# 2. Verify deployment
kubectl get pods -n flowsync-fte
kubectl get services -n flowsync-fte
kubectl get hpa -n flowsync-fte

# 3. Check logs
kubectl logs -n flowsync-fte -l app=fte-api --tail=50
kubectl logs -n flowsync-fte -l app=fte-worker --tail=50

# 4. Port forward for testing
kubectl port-forward -n flowsync-fte svc/fte-api-service 8000:80

# 5. Test health endpoint
curl http://localhost:8000/health
```

## Helm Deployment

```bash
# 1. Add Bitnami repo (for PostgreSQL/Kafka dependencies)
helm repo add bitnami https://charts.bitnami.com/bitnami

# 2. Create values override file
cat > my-values.yaml << EOF
secrets:
  geminiApiKey: "your-actual-api-key"

postgresql:
  enabled: true
  auth:
    password: "secure-password"

kafka:
  enabled: true
EOF

# 3. Install chart
helm install flowsync-fte ./production/k8s -f my-values.yaml

# 4. Upgrade existing deployment
helm upgrade flowsync-fte ./production/k8s -f my-values.yaml

# 5. Uninstall
helm uninstall flowsync-fte
```

## Configuration

### Environment Variables (ConfigMap)

| Variable | Default | Description |
|----------|---------|-------------|
| KAFKA_BOOTSTRAP_SERVERS | kafka:9092 | Kafka broker address |
| DATABASE_HOST | postgres | PostgreSQL host |
| DATABASE_PORT | 5432 | PostgreSQL port |
| LOG_LEVEL | INFO | Logging level |
| MAX_CONCURRENT_CONVERSATIONS | 100 | Max concurrent conversations |
| RESPONSE_TIME_TARGET_MS | 2000 | Target response time |

### Secrets

| Secret | Description |
|--------|-------------|
| GEMINI_API_KEY | Google Gemini API key (required) |
| DATABASE_USER | PostgreSQL username |
| DATABASE_PASSWORD | PostgreSQL password |
| TWILIO_ACCOUNT_SID | Twilio account SID (WhatsApp) |
| TWILIO_AUTH_TOKEN | Twilio auth token |
| GMAIL_API_CREDENTIALS | Gmail API credentials JSON |

## Scaling

### Manual Scaling

```bash
# Scale API
kubectl scale deployment fte-api -n flowsync-fte --replicas=5

# Scale Workers
kubectl scale deployment fte-worker -n flowsync-fte --replicas=10
```

### Automatic Scaling (HPA)

HPA is configured to scale based on:
- CPU utilization (target: 70%)
- Memory utilization (target: 80%)

```bash
# View HPA status
kubectl get hpa -n flowsync-fte

# View metrics
kubectl top pods -n flowsync-fte
```

## Monitoring

### Prometheus Metrics

The application exposes metrics at `/metrics`:
- `fte_messages_processed_total` - Total messages processed
- `fte_response_time_bucket` - Response time histogram
- `fte_escalations_total` - Total escalations
- `fte_errors_total` - Total errors

### Grafana Dashboard

Import the dashboard from `fte-grafana-dashboard` ConfigMap.

### Alerts

Recommended alerts:
- High error rate (>5% over 5 minutes)
- High response time (P95 > 5s over 5 minutes)
- Low pod count (below minReplicas)
- Pod restart count (>3 in 10 minutes)

## Troubleshooting

### Check Pod Status

```bash
kubectl get pods -n flowsync-fte -o wide
kubectl describe pod <pod-name> -n flowsync-fte
```

### View Logs

```bash
# API logs
kubectl logs -n flowsync-fte deployment/fte-api

# Worker logs
kubectl logs -n flowsync-fte deployment/fte-worker

# Follow logs
kubectl logs -n flowsync-fte -l app=fte-api -f
```

### Debug Pod

```bash
kubectl run debug -n flowsync-fte --rm -it --image=busybox -- sh
```

### Common Issues

1. **Pods not starting**: Check secrets are configured correctly
2. **Database connection failed**: Verify DATABASE_HOST and credentials
3. **Kafka connection failed**: Verify KAFKA_BOOTSTRAP_SERVERS
4. **High memory usage**: Increase memory limits in deployment YAML
5. **HPA not scaling**: Check metrics-server is running

## Production Checklist

- [ ] Update secrets with actual values
- [ ] Configure external PostgreSQL (don't use chart in production)
- [ ] Configure external Kafka (don't use chart in production)
- [ ] Set up SSL/TLS for API ingress
- [ ] Configure backup for PostgreSQL
- [ ] Set up log aggregation (ELK, Splunk, etc.)
- [ ] Set up alerting (PagerDuty, OpsGenie)
- [ ] Configure network policies
- [ ] Set up Pod Disruption Budgets
- [ ] Test disaster recovery
- [ ] Document runbooks

## Rollback

```bash
# Kubernetes rollout rollback
kubectl rollout undo deployment/fte-api -n flowsync-fte
kubectl rollout undo deployment/fte-worker -n flowsync-fte

# Helm rollback
helm rollback flowsync-fte <revision>
```

## Update

```bash
# Update image tag
kubectl set image deployment/fte-api fte-api=flowsync/customer-success-fte:v1.1.0 -n flowsync-fte

# Watch rollout status
kubectl rollout status deployment/fte-api -n flowsync-fte
```
