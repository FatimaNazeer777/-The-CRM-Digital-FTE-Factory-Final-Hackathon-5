# FlowSync Customer Success FTE - Quick Start Guide

## Prerequisites (Already Installed ✅)
- Python 3.14.1
- Docker Desktop
- All Python dependencies

---

## Quick Start Commands

### 1. Start Infrastructure (PostgreSQL + Kafka)
```bash
cd "C:\Users\TECHNEZO 03332568818\Desktop\Hackhaton 5\customer-success-fte\customer-success-fte"
docker-compose up -d postgres kafka
```

### 2. Start API Server
```bash
python -m uvicorn production.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### 3. Test the API
```bash
# Health check
curl http://localhost:8000/health

# Or use Python
python -c "import httpx; print(httpx.get('http://localhost:8000/health').json())"
```

### 4. Open API Documentation
```
http://localhost:8000/docs
```

---

## Demo Commands (Copy & Paste)

### Demo 1: Password Reset (AI Handles)
```python
python -c "from production.agent.customer_success_agent import ProductionCustomerSuccessAgent; import asyncio; agent = ProductionCustomerSuccessAgent(); r = asyncio.run(agent.process_message({'channel': 'email', 'customer_email': 'demo@company.com', 'customer_name': 'Sarah Johnson', 'subject': 'Cannot login', 'message': 'I forgot my password'})); print('Ticket:', r['ticket_id']); print('Escalated:', r['escalated'])"
```

### Demo 2: WhatsApp (Short Response)
```python
python -c "from production.agent.customer_success_agent import ProductionCustomerSuccessAgent; import asyncio; agent = ProductionCustomerSuccessAgent(); r = asyncio.run(agent.process_message({'channel': 'whatsapp', 'customer_phone': '+923001234567', 'customer_name': 'Ahmed', 'message': 'how do i add team members?'})); print('Chars:', len(r['response']), '/ 300')"
```

### Demo 3: Escalation (Cancel Subscription)
```python
python -c "from production.agent.customer_success_agent import ProductionCustomerSuccessAgent; import asyncio; agent = ProductionCustomerSuccessAgent(); r = asyncio.run(agent.process_message({'channel': 'web_form', 'customer_email': 'vip@enterprise.com', 'customer_name': 'Enterprise Client', 'subject': 'Cancel Account', 'message': 'We are canceling our subscription'})); print('Escalated:', r['escalated'], 'Reason:', r.get('escalation_reason'))"
```

---

## Run Tests

### Full Test Suite
```bash
python -m pytest tests/test_suite.py -v --tb=short --asyncio-mode=auto
```

### Load Test
```bash
python tests/run_load_test.py
```

---

## Stop Everything

```bash
# Stop API server (Ctrl+C if running in terminal)

# Stop Docker containers
docker-compose down
```

---

## Current Status

| Component | Status |
|-----------|--------|
| PostgreSQL | ✅ Running on port 5432 |
| Kafka | ✅ Running on port 9092 |
| Zookeeper | ✅ Running |
| FastAPI | ✅ Running on port 8000 |
| Database | ✅ 12 tables created |

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/metrics` | GET | Performance metrics |
| `/webhooks/web_form` | POST | Web form submissions |
| `/webhooks/gmail` | POST | Gmail webhooks |
| `/webhooks/whatsapp` | POST | WhatsApp webhooks |
| `/test/process` | POST | Direct agent testing |
| `/docs` | GET | Swagger documentation |

---

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID)
taskkill /F /PID <PID>
```

### Docker Containers Not Starting
```bash
# Check Docker is running
docker ps

# Restart Docker Desktop if needed
```

### Database Connection Failed
```bash
# Restart PostgreSQL container
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

---

*For full documentation, see docs/DEMO_SCRIPT.md and docs/PROJECT_SUMMARY.md*
