# FlowSync AI - Customer Success FTE 🤖

[![Status](https://img.shields.io/badge/status-production--ready-green)]()
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)]()
[![License](https://img.shields.io/badge/license-MIT-blue.svg)]()

> **Intelligent robotic agents working 24/7 to delight your customers across Gmail, WhatsApp, and Web**

## ✨ Features

- 📧 **Gmail Integration** - Automated email support with AI responses
- 💬 **WhatsApp Integration** - Instant messaging via Twilio WhatsApp API
- 🌐 **Web Form Integration** - Embedded support forms with AI responses
- 🤖 **AI-Powered Agent** - Gemini AI with conversation memory
- 🧠 **Smart Memory** - Remembers customer conversations across sessions
- 🎯 **Sentiment Analysis** - Detects customer mood and urgency
- ⚡ **Smart Escalation** - Auto-escalates complex issues to humans

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd customer-success-fte
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
# Copy .env.example to .env and fill in your credentials
cp .env.example .env
```

Edit `.env` with your:
- Gmail API credentials
- Twilio credentials (WhatsApp)
- Gemini API key

### 4. Start the API Server

```bash
uvicorn api.main:app --reload --port 8001
```

### 5. Open the Dashboard

Open `index-robotic.html` in your browser, or run:

```bash
start-dashboard.bat  # Windows
./start-dashboard.sh  # Mac/Linux
```

## 📁 Project Structure

```
customer-success-fte/
├── api/                    # FastAPI backend
│   └── main.py            # API endpoints
├── src/                    # Source code
│   ├── agent/             # AI agent with memory
│   │   ├── prototype.py   # Main AI agent
│   │   └── memory.py      # Conversation memory
│   └── channels/          # Channel handlers
│       ├── gmail_handler.py
│       └── whatsapp_handler.py
├── tests/                  # Test files
│   ├── test_all_channels.py
│   └── test_real_data.py
├── index-robotic.html     # Main website
├── dashboard-elegant.html # Admin dashboard
├── requirements.txt       # Python dependencies
└── .env                   # Environment variables (create from .env.example)
```

## 🧪 Testing

### Run All Tests

```bash
# Test all channels
python tests/test_all_channels.py

# Test with real data
python tests/test_real_data.py
```

### Expected Output

```
🎉 ALL TESTS PASSED! Your FTE is production-ready!
✅ Gmail     — PASSED
✅ WhatsApp  — PASSED
✅ Web Form  — PASSED
✅ AI Agent  — PASSED
```

## 🔧 Configuration

### Gmail Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Gmail API
3. Create OAuth credentials
4. Download `credentials.json`
5. Run authentication: `python gmail_auth_simple.py`

### WhatsApp Setup

1. Go to [Twilio Console](https://console.twilio.com/)
2. Get Account SID and Auth Token
3. Enable WhatsApp sandbox
4. Add credentials to `.env`

### AI Setup

1. Get Gemini API key from [Google AI Studio](https://makersuite.google.com/)
2. Add to `.env`: `GEMINI_API_KEY=your_key_here`

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Server health check |
| `/api/process-message` | POST | Process message through AI |
| `/api/gmail/messages` | GET | Fetch Gmail messages |
| `/api/gmail/send` | POST | Send Gmail message |
| `/api/whatsapp/send` | POST | Send WhatsApp message |
| `/api/escalate` | POST | Escalate to human |

## 🌐 Deployment

### Deploy to Railway

1. Create account at [railway.app](https://railway.app/)
2. Create new project → Deploy from GitHub
3. Add environment variables from `.env`
4. Deploy!

### Deploy to Render

1. Create account at [render.com](https://render.com/)
2. New Web Service → Connect GitHub repo
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables
6. Deploy!

### Deploy to Heroku

```bash
# Install Heroku CLI
heroku login
heroku create your-app-name
heroku config:set GEMINI_API_KEY=your_key
heroku config:set TWILIO_ACCOUNT_SID=your_sid
# ... add all env vars
git push heroku main
```

## 🎯 Usage Examples

### Send Email via API

```python
import httpx

response = httpx.post(
    "http://localhost:8001/api/gmail/send",
    json={
        "to_email": "customer@example.com",
        "subject": "Re: Your Question",
        "body": "Hello! Here's the answer..."
    }
)
```

### Process Message with AI

```python
import httpx

response = httpx.post(
    "http://localhost:8001/api/process-message",
    json={
        "channel": "gmail",
        "customer_email": "customer@example.com",
        "customer_name": "John Doe",
        "subject": "Password Reset",
        "message": "I can't reset my password!"
    }
)

result = response.json()
print(result['response'])
print(result['sentiment'])
print(result['topics'])
```

## 📊 Test Results

```
📧 GMAIL AGENT: ✅ PASSED
   - Handler initialized
   - Connected to Gmail
   - Fetching emails working
   - Sending emails working

💬 WHATSAPP AGENT: ✅ PASSED
   - Twilio credentials validated
   - Account verified
   - Sending messages working

🌐 WEB FORM AGENT: ✅ PASSED
   - Server healthy
   - AI processing working
   - All test cases passed

🤖 AI AGENT: ✅ PASSED
   - Sentiment analysis working
   - Topic detection working
   - Memory tracking working
   - Escalation detection working
```

## 🛠️ Troubleshooting

### Server won't start

```bash
# Check if port is in use
netstat -ano | findstr :8001

# Kill the process or use different port
uvicorn api.main:app --reload --port 8002
```

### Gmail authentication fails

```bash
# Re-run authentication
python gmail_auth_simple.py
```

### WhatsApp messages not sending

1. Check Twilio credentials in `.env`
2. Verify Account SID starts with `AC`
3. Check phone number format: `+923XXXXXXXXX`

## 📝 Environment Variables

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

# App
ENVIRONMENT=development
LOG_LEVEL=INFO
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push to branch: `git push origin feature/new-feature`
5. Submit Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👩‍💻 Author

**Built with ❤️ by Fatima Nazeer**

## 🙏 Acknowledgments

- Gemini AI for powerful language models
- Twilio for WhatsApp Business API
- Google for Gmail API
- FastAPI for the amazing web framework

---

<div align="center">

**🚀 Your Customer Success FTE is ready to delight customers 24/7!**

[Report Bug](https://github.com/your-username/customer-success-fte/issues) · [Request Feature](https://github.com/your-username/customer-success-fte/issues)

</div>
