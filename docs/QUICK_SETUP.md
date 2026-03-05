# 🔐 Quick Account Setup Reference

## Get API Keys (5 minutes)

### 1. Gemini API (Required)
```
1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. Paste in .env: GEMINI_API_KEY=your_key_here
```

### 2. Twilio WhatsApp (Optional - for testing)
```
1. Go to: https://console.twilio.com/
2. Sign up (free trial)
3. Go to: Messaging → Try it out → WhatsApp
4. Send "join" to +14155238886 on WhatsApp
5. Copy Account SID and Auth Token
6. Paste in .env
```

### 3. Gmail API (Optional - advanced)
```
1. Go to: https://console.cloud.google.com/
2. Create project
3. Enable Gmail API
4. Create Service Account
5. Download JSON key
6. Paste JSON in .env
```

---

## Quick Test (No Setup Required)

You can test WITHOUT real accounts using the dashboard:

```bash
# Dashboard already works with mock data
http://localhost:8000

# Test scenarios work immediately
- Click "Password Reset" → See AI response
- Click "Cancel" → See escalation
```

---

## Enable Real Integrations

### For Email Testing:
1. Get Gemini API key (2 minutes)
2. Update .env file
3. Restart server
4. Send real emails!

### For WhatsApp Testing:
1. Get Twilio account (5 minutes)
2. Join WhatsApp sandbox
3. Update .env with credentials
4. Set ngrok webhook
5. Send real WhatsApp messages!

---

## Update .env File

```bash
# Copy example
copy .env.example .env

# Edit .env with your favorite text editor
notepad .env

# Add your keys:
GEMINI_API_KEY=AIzaSy...your_key_here
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=your_token
```

---

## Verify Setup

```bash
# Run setup wizard
python scripts/setup_accounts.py

# Or test manually
python -c "
from dotenv import load_dotenv
import os
load_dotenv()
print('Gemini configured:', bool(os.getenv('GEMINI_API_KEY')))
print('Twilio configured:', bool(os.getenv('TWILIO_ACCOUNT_SID')))
"
```

---

## Test Real Integration

### Test with Real Email:
```bash
# 1. Send email to your support address
# 2. Check if webhook receives it
# 3. Verify AI response
```

### Test with Real WhatsApp:
```bash
# 1. Send WhatsApp to Twilio sandbox number
# 2. Check Twilio console for delivery
# 3. Verify AI response arrives
```

---

## Troubleshooting

### "Invalid API Key"
- Check key is copied correctly (no spaces)
- Ensure Gemini API is enabled
- Check quota limits

### "Webhook not receiving"
- Use ngrok for local testing
- Update webhook URL in Twilio console
- Check firewall settings

### "Database connection failed"
- Ensure Docker containers running: `docker-compose ps`
- Check DATABASE_URL in .env
- Verify PostgreSQL is accessible

---

## Production Checklist

- [ ] Gemini API paid tier (remove quota limits)
- [ ] Twilio production number (not sandbox)
- [ ] Gmail domain-wide delegation
- [ ] SSL/TLS for webhooks
- [ ] Proper domain (not ngrok)
- [ ] Environment variables secured
- [ ] Monitoring enabled
- [ ] Backups configured

---

**Need help? See docs/REAL_ACCOUNT_SETUP.md for detailed guide**
