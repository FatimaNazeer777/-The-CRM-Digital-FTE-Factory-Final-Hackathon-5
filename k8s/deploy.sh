#!/bin/bash
# FlowSync Customer Success FTE - Kubernetes Deployment Script

set -e

NAMESPACE="flowsync-fte"
IMAGE_NAME="flowsync-fte"
IMAGE_TAG="${IMAGE_TAG:-latest}"

echo "=============================================="
echo "FlowSync FTE - Kubernetes Deployment"
echo "=============================================="

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    echo "[ERROR] kubectl is not installed or not in PATH"
    exit 1
fi

# Check cluster connection
if ! kubectl cluster-info &> /dev/null; then
    echo "[ERROR] Cannot connect to Kubernetes cluster"
    exit 1
fi

echo "[OK] Connected to Kubernetes cluster"

# Build Docker image
echo ""
echo "[INFO] Building Docker image..."
docker build -t ${IMAGE_NAME}:${IMAGE_TAG} .

# Load image into kind/minikube if using local cluster
if kubectl get nodes -o jsonpath='{.items[0].status.nodeInfo.containerRuntimeVersion}' | grep -q "containerd\|docker"; then
    echo "[INFO] Loading image into cluster..."
    if command -v minikube &> /dev/null && minikube status &> /dev/null; then
        minikube image load ${IMAGE_NAME}:${IMAGE_TAG}
    elif command -v kind &> /dev/null; then
        kind load docker-image ${IMAGE_NAME}:${IMAGE_TAG}
    fi
fi

# Apply Kubernetes manifests
echo ""
echo "[INFO] Applying Kubernetes manifests..."

# Apply in order
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml
kubectl apply -f k8s/02-secret.yaml || echo "[WARN] Secret already exists. Update with: kubectl apply -f k8s/02-secret.yaml"

echo "[INFO] Waiting for namespace to be ready..."
sleep 5

kubectl apply -f k8s/10-postgres.yaml
kubectl apply -f k8s/11-kafka.yaml
kubectl apply -f k8s/12-zookeeper.yaml

echo "[INFO] Waiting for infrastructure to be ready (30s)..."
sleep 30

kubectl apply -f k8s/20-api-deployment.yaml
kubectl apply -f k8s/21-ingress.yaml
kubectl apply -f k8s/30-monitoring.yaml

echo ""
echo "[OK] All manifests applied!"

# Show status
echo ""
echo "=============================================="
echo "Deployment Status"
echo "=============================================="
kubectl get pods -n ${NAMESPACE}
kubectl get services -n ${NAMESPACE}
kubectl get ingress -n ${NAMESPACE}

echo ""
echo "=============================================="
echo "Access Information"
echo "=============================================="
echo "API Docs: http://localhost:8000/docs"
echo "Health Check: http://localhost:8000/health"

# Port forward for local access
echo ""
read -p "Start port forwarding? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "[INFO] Starting port forwarding..."
    kubectl port-forward svc/flowsync-fte-api 8000:80 -n ${NAMESPACE}
fi
