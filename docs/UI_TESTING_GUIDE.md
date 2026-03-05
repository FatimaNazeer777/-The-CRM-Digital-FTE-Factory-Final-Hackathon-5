# FlowSync Customer Success FTE - Beautiful UI Testing Guide

## 🎨 Dashboard Features

The FlowSync Test Dashboard provides a beautiful, interactive UI for testing the AI agent:

### Features
- ✅ **3 Channel Testing** - Email, WhatsApp, Web Form
- ✅ **Quick Scenarios** - One-click test scenarios
- ✅ **Live Metrics** - Real-time system metrics
- ✅ **Test History** - Track all your tests
- ✅ **Escalation Tracking** - See which tests triggered escalation
- ✅ **Response Preview** - See full AI responses

---

## 🚀 Quick Start

### Option 1: Double-click the launcher
```
start-ui.bat
```

### Option 2: Manual start
```bash
# Start the API server
python -m uvicorn production.api.main:app --host 0.0.0.0 --port 8000

# Open in browser
http://localhost:8000
```

---

## 📋 Dashboard Sections

### 1. Test Agent Panel (Main)
- **Channel Selector**: Choose Email, WhatsApp, or Web Form
- **Customer Info**: Name and contact (email/phone)
- **Subject & Message**: What the customer is asking
- **Run Test Button**: Send to AI agent
- **Response Box**: See the AI's response with escalation status

### 2. Quick Scenarios
Pre-configured test scenarios:
- 🔑 **Password Reset** - Common AI-handled query
- 👥 **Add Team** - How-to question
- ❌ **Cancel** - Churn risk (triggers escalation)
- 🔗 **Integration** - Technical question
- 🔒 **Security** - Security concern (triggers escalation)
- 💳 **Billing** - Billing question

### 3. System Metrics
- Tests Run counter
- Escalations counter
- Live metrics from API

### 4. Test History
- All tests you've run
- Shows escalated vs handled
- Timestamp for each test

---

## 🧪 Testing Workflows

### Workflow 1: Test All Channels
1. Select **Email** channel
2. Enter customer details
3. Type a question (or use Quick Scenario)
4. Click **Run Test**
5. Review response
6. Repeat for **WhatsApp** and **Web Form**

### Workflow 2: Test Escalation Logic
1. Click **Cancel** quick scenario
2. Observe: `⚠️ Escalated` badge
3. Check escalation reason
4. Compare with **Password Reset** (should be `✅ AI Handled`)

### Workflow 3: Load Testing via UI
1. Run multiple quick scenarios rapidly
2. Watch test counter increase
3. Monitor escalation counter
4. Check history for patterns

---

## 🎯 What to Look For

### ✅ Expected Behaviors

| Scenario | Channel | Expected Result |
|----------|---------|-----------------|
| Password Reset | Any | ✅ AI Handled |
| Add Team Members | Any | ✅ AI Handled |
| Cancel Subscription | Any | ⚠️ Escalated |
| Security Breach | Any | ⚠️ Escalated |
| Integration Help | Any | ✅ AI Handled |
| Billing Question | Any | ⚠️ Escalated |

### Channel-Specific Checks

**Email:**
- Response should have greeting ("Dear {Name}")
- Response should have signature
- Can be longer (up to 500 words)

**WhatsApp:**
- Response under 300 characters
- Casual tone
- No formal greeting/signature

**Web Form:**
- Semi-formal tone
- 100-300 words
- Ticket reference included

---

## 📊 Metrics Dashboard

Click **Refresh Metrics** to see:
- **Messages Processed**: Total messages handled
- **Escalations**: How many were escalated
- **Avg Response Time**: Performance metric
- **Last Updated**: When metrics were refreshed

---

## 🐛 Troubleshooting

### Dashboard won't load
```bash
# Check if server is running
curl http://localhost:8000/health

# If not running, start it:
python -m uvicorn production.api.main:app --host 0.0.0.0 --port 8000
```

### Tests fail with "Connection Error"
- Ensure API server is running
- Check port 8000 is not in use
- Verify PostgreSQL and Kafka are running:
  ```bash
  docker-compose ps
  ```

### Responses show "technical difficulties"
- This is expected in development mode
- Gemini API free tier has quota limits
- System gracefully falls back to helpful messages

---

## 🎨 UI Customization

The dashboard uses CSS variables for easy theming:

```css
:root {
    --primary: #6366f1;      /* Main brand color */
    --success: #10b981;      /* Success states */
    --warning: #f59e0b;      /* Warnings */
    --danger: #ef4444;       /* Errors/escalations */
}
```

---

## 📱 Mobile Testing

The dashboard is responsive! Test on mobile:
1. Find your computer's IP address
2. Access: `http://YOUR_IP:8000`
3. Test mobile experience

---

## 🎓 Demo Mode for Presentations

For hackathon demos:
1. Open dashboard
2. Run **Password Reset** (show AI handling)
3. Run **Cancel Subscription** (show escalation)
4. Point out:
   - Ticket IDs generated
   - Escalation reasons captured
   - Channel-specific formatting
   - Test history tracking

---

## 🔗 Related Links

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Metrics**: http://localhost:8000/metrics

---

*For more details, see docs/DEMO_SCRIPT.md and docs/PROJECT_SUMMARY.md*
