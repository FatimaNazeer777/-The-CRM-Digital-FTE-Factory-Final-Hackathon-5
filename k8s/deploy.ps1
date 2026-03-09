# FlowSync Customer Success FTE - Kubernetes Deployment Script (PowerShell)

$NAMESPACE = "flowsync-fte"
$IMAGE_NAME = "flowsync-fte"
$IMAGE_TAG = if ($env:IMAGE_TAG) { $env:IMAGE_TAG } else { "latest" }

Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "FlowSync FTE - Kubernetes Deployment" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan

# Check if kubectl is available
if (-not (Get-Command kubectl -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] kubectl is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Check cluster connection
if (-not (kubectl cluster-info -ErrorAction SilentlyContinue)) {
    Write-Host "[ERROR] Cannot connect to Kubernetes cluster" -ForegroundColor Red
    exit 1
}

Write-Host "[OK] Connected to Kubernetes cluster" -ForegroundColor Green

# Build Docker image
Write-Host ""
Write-Host "[INFO] Building Docker image..." -ForegroundColor Yellow
docker build -t "${IMAGE_NAME}:${IMAGE_TAG}" .

# Load image into kind/minikube if using local cluster
Write-Host "[INFO] Checking cluster type..."
if (kubectl get nodes -o jsonpath='{.items[0].status.nodeInfo.containerRuntimeVersion}' | Select-String "containerd|docker") {
    Write-Host "[INFO] Loading image into cluster..." -ForegroundColor Yellow
    if (Get-Command minikube -ErrorAction SilentlyContinue) {
        minikube image load "${IMAGE_NAME}:${IMAGE_TAG}"
    }
    if (Get-Command kind -ErrorAction SilentlyContinue) {
        kind load docker-image "${IMAGE_NAME}:${IMAGE_TAG}"
    }
}

# Apply Kubernetes manifests
Write-Host ""
Write-Host "[INFO] Applying Kubernetes manifests..." -ForegroundColor Yellow

# Apply in order
kubectl apply -f k8s/00-namespace.yaml
kubectl apply -f k8s/01-configmap.yaml
kubectl apply -f k8s/02-secret.yaml

Write-Host "[INFO] Waiting for namespace to be ready..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

kubectl apply -f k8s/10-postgres.yaml
kubectl apply -f k8s/11-kafka.yaml
kubectl apply -f k8s/12-zookeeper.yaml

Write-Host "[INFO] Waiting for infrastructure to be ready (30s)..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

kubectl apply -f k8s/20-api-deployment.yaml
kubectl apply -f k8s/21-ingress.yaml
kubectl apply -f k8s/30-monitoring.yaml

Write-Host ""
Write-Host "[OK] All manifests applied!" -ForegroundColor Green

# Show status
Write-Host ""
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "Deployment Status" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
kubectl get pods -n $NAMESPACE
kubectl get services -n $NAMESPACE
kubectl get ingress -n $NAMESPACE

Write-Host ""
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "Access Information" -ForegroundColor Cyan
Write-Host "==============================================" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Green
Write-Host "Health Check: http://localhost:8000/health" -ForegroundColor Green

# Port forward for local access
Write-Host ""
$response = Read-Host "Start port forwarding? (y/n)"
if ($response -match '^[Yy]$') {
    Write-Host "[INFO] Starting port forwarding..." -ForegroundColor Yellow
    kubectl port-forward svc/flowsync-fte-api 8000:80 -n $NAMESPACE
}
