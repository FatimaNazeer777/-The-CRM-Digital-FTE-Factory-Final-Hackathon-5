# Whapi WhatsApp Integration Setup Guide

## 🚀 Quick Setup (5 Minutes)

### Step 1: Create Whapi Account
1. Go to **https://whapi.io/**
2. Click **"Sign Up"**
3. Enter email and password
4. Verify email

### Step 2: Connect WhatsApp
1. Login to **https://whapi.io/dashboard**
2. Click **"Create Instance"**
3. Name it: `FlowSync Support`
4. **Scan QR code** with your WhatsApp phone:
   - Open WhatsApp → Settings → Linked Devices → Link a Device
5. Wait for "Connected" status

### Step 3: Get Credentials
From Whapi dashboard, copy:
- **API Key** (e.g., `whapi_abc123xyz...`)
- **WhatsApp ID** (your instance ID)

### Step 4: Update .env File
Open `.env` and add:
```env
WHAPI_API_KEY=whapi_your_actual_api_key_here
WHAPI_WHATSAPP_ID=your_instance_id_here
```

### Step 5: Restart Server
```bash
# Stop current server (Ctrl+C)
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000
```

---

## 🧪 Test Integration

### Send Test Message
```bash
curl -X POST "http://localhost:8000/api/channels/whatsapp/send?to=+923001234567&message=Hello from FlowSync!"
```

### Check Device Status
```bash
curl http://localhost:8000/api/channels/whatsapp/device
```

---

## 🔗 Configure Webhook (Receive Messages)

### In Whapi Dashboard:
1. Go to **Settings → Webhooks**
2. Click **"Add Webhook"**
3. Configure:
   - **URL:** `https://yourdomain.com/api/channels/whatsapp/webhook`
   - **Events:** Select `message`, `status`
4. Click **"Save"**

### For Local Testing (ngrok):
```bash
# In new terminal:
ngrok http 8000

# Copy https URL and update webhook:
https://abc123.ngrok.io/api/channels/whatsapp/webhook
```

---

## 📊 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/channels/whatsapp/send` | POST | Send message |
| `/api/channels/whatsapp/webhook` | POST | Receive webhook |
| `/api/channels/whatsapp/device` | GET | Device status |

---

## 💻 Code Examples

### Send Text Message
```python
from src.channels.whatsapp_handler import send_whatsapp_message

result = send_whatsapp_message(
    to='+923001234567',
    message='Hello! How can we help?'
)
print(result)  # {'status': 'sent', 'message_id': '...'}
```

### Send Button Message
```python
from src.channels.whatsapp_handler import whatsapp_handler

buttons = [
    {"id": "yes", "text": "Yes"},
    {"id": "no", "text": "No"}
]

result = whatsapp_handler.send_button_message(
    to='+923001234567',
    text='Are you interested?',
    buttons=buttons
)
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| Mock mode | Add WHAPI_API_KEY and WHAPI_WHATSAPP_ID to .env |
| Not connected | Scan QR code in Whapi dashboard |
| Webhook not working | Check URL is publicly accessible (use ngrok) |
| Message fails | Verify phone number has country code (+92...) |

---

## 📁 Files

- `src/channels/whatsapp_handler.py` - Whapi integration
- `api/main.py` - API endpoints
- `.env` - Credentials

---

## 🆘 Support

- **Docs:** https://docs.whapi.io/
- **Dashboard:** https://whapi.io/dashboard
- **Email:** support@whapi.io
