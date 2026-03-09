# FlowSync Customer Success FTE

AI-powered customer success agent supporting multiple channels (Gmail, WhatsApp, Web Form).

## 🚀 Quick Start (Windows)

### Option 1: One-Click Setup
```cmd
RUN.bat
```

### Option 2: Manual Setup (4 Commands)
```cmd
setup.bat
notepad .env
start.bat
start index.html
```

See `SETUP_COMMANDS.txt` for detailed instructions.

---

## 📁 Project Structure

```
customer-success-fte/
├── index.html              ⭐ Main UI Dashboard
├── config.py               AI configuration (Gemini)
├── requirements.txt        Python dependencies
├── docker-compose.yml      Docker infrastructure
├── .env.example            Environment variables template
├── pytest.ini              Pytest configuration
│
├── api/                    FastAPI endpoints
│   └── main.py            API server
│
├── src/                    Source code
│   ├── agent/             Customer Success Agent
│   ├── ai/                AI services (Gemini, Sentiment)
│   ├── channels/          Channel handlers (Gmail, WhatsApp)
│   ├── db/                Database layer (SQLAlchemy)
│   └── kafka/             Kafka producers/consumers
│
├── migrations/             Database migrations
│   ├── 001_initial_schema.sql
│   └── run_migrations.py
│
├── k8s/                    Kubernetes manifests
│   ├── 00-namespace.yaml
│   ├── 01-configmap.yaml
│   ├── 02-secret.yaml
│   ├── 10-postgres.yaml
│   ├── 11-kafka.yaml
│   ├── 12-zookeeper.yaml
│   ├── 20-api-deployment.yaml
│   ├── 21-ingress.yaml
│   ├── 30-monitoring.yaml
│   └── deploy.ps1/sh
│
├── tests/                  Test suite
│   ├── test_agent.py      Agent tests
│   ├── test_comprehensive.py  Full test suite
│   └── load/
│       └── locustfile.py  Load testing
│
├── context/                Company documentation
├── docs/                   Additional docs
└── production/             Production configs
```

---

## 🎯 Features

### Core Features
- ✅ **Multi-Channel Support**: Gmail, WhatsApp, Web Form
- ✅ **AI-Powered Responses**: Google Gemini integration
- ✅ **Sentiment Analysis**: Detect urgency and emotions
- ✅ **Auto-Escalation**: Smart routing for urgent tickets
- ✅ **Conversation Memory**: Context-aware responses
- ✅ **Knowledge Base**: Searchable help articles

### Infrastructure
- ✅ **PostgreSQL Database**: 9 tables with relationships
- ✅ **Kafka Message Queue**: 4 topics for events
- ✅ **Docker Compose**: Local development setup
- ✅ **Kubernetes**: Production-ready manifests (13 files)
- ✅ **Horizontal Pod Autoscaling**: Auto-scale based on load

### Quality Assurance
- ✅ **Comprehensive Tests**: 27+ test cases
- ✅ **Load Testing**: Locust-based performance tests
- ✅ **API Documentation**: Auto-generated OpenAPI/Swagger
- ✅ **Health Checks**: Monitoring endpoints

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file from `.env.example`:

```bash
# AI Configuration
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.0-flash

# Gmail OAuth2
GMAIL_CREDENTIALS=credentials.json
GMAIL_SUPPORT_EMAIL=support@flowsync.io

# WhatsApp (Whapi)
WHAPI_API_KEY=your_whapi_key
WHAPI_WHATSAPP_ID=your_whatsapp_id

# Database
DATABASE_URL=postgresql://fte_user:changeme@localhost:5432/fte_db

# Kafka
KAFKA_BROKER=localhost:9092
ENABLE_KAFKA=false  # Set to true for production
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Root endpoint |
| GET | `/health` | Health check |
| POST | `/api/tickets/submit` | Submit support ticket |
| GET | `/api/tickets` | List all tickets |
| GET | `/api/tickets/{id}` | Get ticket by ID |
| GET | `/api/stats` | Get statistics |
| POST | `/api/channels/gmail/webhook` | Gmail webhook |
| POST | `/api/channels/whatsapp/webhook` | WhatsApp webhook |

### API Documentation
Once the API is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 🧪 Testing

### Run Unit Tests
```bash
pytest tests/ -v
```

### Run with Coverage
```bash
pytest --cov=src --cov=api --cov-report=html
```

### Run Load Tests
```bash
# Install locust
pip install locust

# Start load testing UI
locust -f tests/load/locustfile.py --host=http://localhost:8000

# Open browser to http://localhost:8089
```

---

## 🐳 Docker Deployment

### Start Infrastructure
```bash
docker-compose up -d postgres kafka zookeeper
```

### Check Status
```bash
docker-compose ps
```

### View Logs
```bash
docker-compose logs -f
```

### Stop Infrastructure
```bash
docker-compose down
```

---

## ☸️ Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (minikube, kind, or cloud)
- kubectl configured
- Docker image built

### Deploy
```bash
# Windows
.\k8s\deploy.ps1

# Linux/Mac
bash k8s/deploy.sh
```

### Manual Deployment
```bash
# Apply all manifests
kubectl apply -f k8s/

# Check status
kubectl get pods -n flowsync-fte
kubectl get services -n flowsync-fte
```

### Access API
```bash
# Port forward
kubectl port-forward svc/flowsync-fte-api 8000:80 -n flowsync-fte
```

---

## 📊 Database Schema

### Tables
1. **customers** - Customer information
2. **tickets** - Support tickets
3. **responses** - Agent responses
4. **channels** - Channel configurations
5. **sentiment_analysis** - AI sentiment results
6. **escalations** - Escalated tickets
7. **knowledge_base** - Help articles
8. **audit_logs** - System audit trail
9. **session_data** - Conversation context

### Run Migrations
```bash
# Using SQLAlchemy (recommended)
python migrations/run_migrations.py --method sqlalchemy

# Using raw SQL
python migrations/run_migrations.py --method sql
```

---

## 🤖 AI Integration

### Supported AI Models
- **Google Gemini** (default): `gemini-2.0-flash`
- **OpenAI GPT** (fallback): Configure via `OPENAI_API_KEY`

### AI Features
- Response generation
- Sentiment analysis
- Knowledge base search
- Auto-categorization

### Disable AI (Use Templates)
```bash
# In .env
ENABLE_AI_RESPONSES=false
```

---

## 📈 Monitoring

### Metrics Endpoints
- `/health` - Health check
- `/api/stats` - Support statistics
- `/metrics` - Prometheus metrics (when enabled)

### Grafana Dashboard
Import the dashboard from `k8s/30-monitoring.yaml` for visual monitoring.

---

## 🔐 Security

### Best Practices
1. Never commit `.env` file
2. Rotate API keys regularly
3. Use HTTPS in production
4. Enable authentication for admin endpoints
5. Review audit logs regularly

### Secrets Management
```bash
# Kubernetes secrets
kubectl create secret generic flowsync-fte-secrets \
  --from-env-file=.env.secrets \
  -n flowsync-fte
```

---

## 🛠️ Troubleshooting

### API Won't Start
```bash
# Check dependencies
pip install -r requirements.txt

# Check environment
python -c "from dotenv import load_dotenv; load_dotenv(); print('OK')"
```

### Database Connection Failed
```bash
# Start PostgreSQL
docker-compose up -d postgres

# Check connection
docker-compose exec postgres psql -U fte_user -d fte_db -c "SELECT 1"
```

### Kafka Not Working
```bash
# Kafka is disabled by default
# Enable in .env: ENABLE_KAFKA=true
# Start Kafka: docker-compose up -d kafka zookeeper
```

---

## 📝 License

Built for Hackathon 5

---

## 👥 Support

- **Email**: support@flowsync.io
- **Docs**: `docs/` folder
- **API**: `http://localhost:8000/docs`

---

Built with ❤️ by Fatima Nazeer
