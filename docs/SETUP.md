# FlowSync Customer Success FTE - Setup Guide

Complete setup guide for all components.

---

## 📋 Prerequisites

### Required
- Python 3.11 or higher
- pip (Python package manager)
- Git

### Optional (for full features)
- Docker Desktop (for PostgreSQL, Kafka)
- Kubernetes cluster (minikube, kind, or cloud)
- Google Gemini API key

---

## 🔧 Step-by-Step Setup

### Step 1: Install Python Dependencies

```bash
# Navigate to project directory
cd customer-success-fte

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

```bash
# Copy the example environment file
# Windows:
copy .env.example .env
# Linux/Mac:
cp .env.example .env

# Edit .env file with your values
# Required for AI features:
GEMINI_API_KEY=your_actual_api_key_here

# Optional - for database:
DATABASE_URL=postgresql://fte_user:changeme@localhost:5432/fte_db

# Optional - for Gmail integration:
GMAIL_CREDENTIALS=credentials.json

# Optional - for WhatsApp integration:
WHAPI_API_KEY=your_whapi_key
WHAPI_WHATSAPP_ID=your_whatsapp_id
```

### Step 3: Get API Keys

#### Google Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key to your `.env` file

#### Gmail OAuth2 (Optional)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth2 credentials
5. Download as `credentials.json`
6. Place in project root

#### Whapi WhatsApp (Optional)
1. Go to [Whapi.io](https://whapi.io/)
2. Create an account
3. Get your API key and WhatsApp ID
4. Add to `.env` file

### Step 4: Start Infrastructure (Optional)

```bash
# Start PostgreSQL and Kafka with Docker
docker-compose up -d postgres kafka zookeeper

# Verify services are running
docker-compose ps
```

### Step 5: Initialize Database (Optional)

```bash
# Run database migrations
python migrations/run_migrations.py

# You should see: [OK] Database initialized successfully
```

### Step 6: Start the API Server

```bash
# Development mode (auto-reload on changes)
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Step 7: Open the UI

```bash
# Windows:
start index.html

# Mac:
open index.html

# Linux:
xdg-open index.html
```

Or simply double-click `index.html` in your file explorer.

---

## ✅ Verify Installation

### Test API Health
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2026-03-08T...",
  "version": "1.0.0"
}
```

### Test Ticket Submission
```bash
curl -X POST http://localhost:8000/api/tickets/submit \
  -H "Content-Type: application/json" \
  -d '{
    "channel": "webform",
    "customer_name": "Test User",
    "customer_email": "test@example.com",
    "subject": "Test Ticket",
    "message": "This is a test"
  }'
```

### Open API Documentation
Visit: http://localhost:8000/docs

---

## 🧪 Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest --cov=src --cov=api --cov-report=html

# Run specific test file
pytest tests/test_agent.py -v

# Run load tests (separate terminal)
locust -f tests/load/locustfile.py --host=http://localhost:8000
```

---

## 🐛 Troubleshooting

### "Module not found" Error
```bash
# Make sure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### "Database connection failed" Error
```bash
# Start PostgreSQL
docker-compose up -d postgres

# Or disable database in .env
ENABLE_DATABASE=false
```

### "GEMINI_API_KEY not found" Warning
```bash
# AI features will use fallback templates
# To enable AI, get a key from Google AI Studio
# Add to .env: GEMINI_API_KEY=your_key
```

### Port 8000 Already in Use
```bash
# Use a different port
python -m uvicorn api.main:app --reload --port 8001

# Update UI API_BASE_URL in index.html if needed
```

---

## 📁 Project Structure Quick Reference

```
customer-success-fte/
├── index.html           # Main UI - Open this!
├── api/main.py          # FastAPI server
├── src/
│   ├── agent/           # Customer Success Agent
│   ├── ai/              # AI Services
│   ├── channels/        # Gmail, WhatsApp handlers
│   ├── db/              # Database layer
│   └── kafka/           # Kafka integration
├── migrations/          # Database migrations
├── k8s/                 # Kubernetes manifests
├── tests/               # Test suite
└── docs/                # Documentation
```

---

## 🚀 Next Steps

1. **Customize Responses**: Edit `src/agent/customer_success_agent.py`
2. **Add Knowledge Base**: Insert articles into `knowledge_base` table
3. **Configure Channels**: Set up Gmail/WhatsApp webhooks
4. **Deploy to Production**: Follow `docs/DEPLOYMENT.md`

---

## 📞 Support

- **Documentation**: See `docs/` folder
- **API Docs**: http://localhost:8000/docs
- **Issues**: Check logs with `docker-compose logs -f`

---

Built with ❤️ by Fatima Nazeer
