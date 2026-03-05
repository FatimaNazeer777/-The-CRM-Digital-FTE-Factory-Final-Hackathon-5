# FlowSync FTE - UI Integration Guide

## 🎉 Complete Integration Status

All 3 channels are now fully integrated with the UI dashboard:

| Channel | Status | UI Integration | API Endpoints |
|---------|--------|----------------|---------------|
| 📧 Gmail | ✅ Working | Connected | `/api/gmail/messages`, `/api/gmail/send` |
| 💬 WhatsApp | ✅ Working | Connected | `/api/whatsapp/messages`, `/api/whatsapp/send` |
| 🌐 Web Form | ✅ Working | Connected | `/api/webform/submissions`, `/api/webform/respond` |
| 🤖 AI Agent | ✅ Working | Connected | `/api/process-message`, `/api/escalate` |

---

## 📁 Files Created/Updated

### New Files
- `dashboard.html` - Complete UI dashboard with all channels integrated
- `UI_INTEGRATION_GUIDE.md` - This guide

### Updated Files
- `api/main.py` - Added all API endpoints for UI integration
- `.gitignore` - Added credential file patterns
- `tests/test_all_channels.py` - Fixed encoding and env loading issues

---

## 🚀 Quick Start

### 1. Start the API Server
```bash
uvicorn api.main:app --reload --port 8000
```

Or use the start script:
```bash
start-ui.bat
```

### 2. Open the Dashboard
Open `dashboard.html` in your browser, or navigate to:
```
http://localhost:8000
```

### 3. Test All Channels
Click "Test Channels" button or run:
```bash
python tests/test_all_channels.py
```

---

## 🎯 Dashboard Features

### Sidebar - Channel Overview
- **Channel Cards**: View status and stats for each channel
- **Real-time Stats**: Unread and processed message counts
- **Quick Actions**: Refresh all channels, run tests

### Main Panel - Message List
- **Filter by Channel**: Switch between Gmail, WhatsApp, Web Form
- **Message Cards**: View sender, subject, preview
- **Smart Tags**: Sentiment, topics, escalation status
- **Auto-refresh**: Updates every 30 seconds

### Detail Panel - Message View
- **Full Message**: Complete message content
- **Conversation History**: Previous exchanges with customer
- **AI Response**: Generated response with sentiment analysis
- **Action Buttons**:
  - ✉️ Send Response - Send AI-generated reply
  - ✏️ Edit - Modify response before sending
  - ⚠️ Escalate - Flag for human review

---

## 📡 API Endpoints

### AI Agent
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/process-message` | POST | Process message through AI agent |
| `/api/escalate` | POST | Mark message for escalation |

### Gmail
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/gmail/messages` | GET | Fetch Gmail messages |
| `/api/gmail/send` | POST | Send Gmail reply |

### WhatsApp
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/whatsapp/messages` | GET | Get WhatsApp history |
| `/api/whatsapp/send` | POST | Send WhatsApp message |
| `/webhooks/whatsapp` | POST | Twilio webhook (incoming) |
| `/webhooks/whatsapp/status` | POST | Status updates |

### Web Form
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/webform/submissions` | GET | Get form submissions |
| `/api/webform/respond` | POST | Send response to submitter |

---

## 🧪 Testing

### Test All Channels
```bash
python tests/test_all_channels.py
```

Expected output:
```
==================================================
  📊 FINAL TEST RESULTS
==================================================

  ✅ Gmail     — PASSED
  ✅ WhatsApp  — PASSED
  ✅ Web Form  — PASSED

  🎉 ALL 3 CHANNELS WORKING! Your FTE is ready!
```

### Test Individual Endpoints

```bash
# Test health
curl http://localhost:8000/health

# Test Gmail
curl http://localhost:8000/api/gmail/messages

# Test AI processing
curl -X POST http://localhost:8000/api/process-message \
  -H "Content-Type: application/json" \
  -d '{"channel":"gmail","customer_email":"test@example.com","customer_name":"Test User","subject":"Help","message":"I need help"}'
```

---

## 🔧 Configuration

### Environment Variables (.env)

```env
# Gmail
GMAIL_CREDENTIALS=your_api_key
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_secret
GMAIL_ADDRESS=your_email@gmail.com

# Twilio/WhatsApp
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
MY_WHATSAPP_NUMBER=+923XXXXXXXXX

# AI
GEMINI_API_KEY=your_gemini_key
```

---

## 🎨 UI Customization

### Colors
Edit CSS variables in `dashboard.html`:
```css
:root {
    --accent-teal: #14b8a6;
    --accent-blue: #3b82f6;
    --accent-purple: #8b5cf6;
    --accent-pink: #ec4899;
}
```

### Layout
The dashboard uses a 3-column grid:
- **Sidebar** (280px): Channel navigation
- **Main** (flex): Message list
- **Detail** (350px): Message view

---

## 🐛 Troubleshooting

### Dashboard not loading?
1. Check server is running: `http://localhost:8000/health`
2. Clear browser cache
3. Check browser console for errors

### API endpoints returning 500?
1. Check `.env` file has all required variables
2. Verify credentials are valid
3. Check server logs for details

### WhatsApp not sending?
1. Verify Twilio credentials in `.env`
2. Check account SID starts with `AC`
3. Ensure phone numbers are in E.164 format

### Gmail not connecting?
1. Re-authenticate: `python gmail_auth_simple.py`
2. Check `token.json` exists
3. Verify Gmail API is enabled

---

## 📊 Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Dashboard UI                         │
│                   (dashboard.html)                      │
└─────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/REST
                            ▼
┌─────────────────────────────────────────────────────────┐
│                   FastAPI Server                        │
│                    (api/main.py)                        │
├──────────────┬──────────────┬──────────────────────────┤
│  AI Agent    │   Gmail      │      WhatsApp            │
│  Endpoint    │  Endpoint    │      Endpoint            │
└──────────────┴──────────────┴──────────────────────────┘
       │                │                  │
       ▼                ▼                  ▼
┌─────────────┐  ┌─────────────┐   ┌─────────────┐
│ Customer    │  │   Gmail     │   │   Twilio    │
│ Success     │  │   Handler   │   │   Handler   │
│ Agent       │  │             │   │             │
└─────────────┘  └─────────────┘   └─────────────┘
       │                │                  │
       ▼                ▼                  ▼
┌─────────────┐  ┌─────────────┐   ┌─────────────┐
│  Gemini AI  │  │ Gmail API   │   │ Twilio API  │
└─────────────┘  └─────────────┘   └─────────────┘
```

---

## ✅ Next Steps

1. **Production Deployment**
   - Set up proper authentication
   - Configure CORS for production domain
   - Add rate limiting

2. **Database Integration**
   - Store messages in PostgreSQL
   - Add conversation persistence
   - Implement analytics

3. **Enhanced AI**
   - Fine-tune response generation
   - Add multi-language support
   - Implement learning from feedback

4. **Advanced Features**
   - Add Slack channel
   - Implement chatbot mode
   - Add analytics dashboard

---

## 📞 Support

For issues or questions:
- Check server logs: `server.log`
- Run diagnostics: `python tests/test_all_channels.py`
- Review documentation: `README.md`, `QUICKSTART.md`
