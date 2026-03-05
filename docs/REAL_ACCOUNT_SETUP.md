# FlowSync Customer Success FTE - Real Account Integration Guide

## 🔐 Configuration File (.env)

Copy `.env.example` to `.env` and fill in your real credentials:

```bash
# API Keys
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Gmail Configuration
GMAIL_API_CREDENTIALS={"type":"service_account","project_id":"your-project","private_key_id":"..."}
GMAIL_SUPPORT_EMAIL=support@yourcompany.com

# Twilio WhatsApp Configuration
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=+1234567890

# Database
DATABASE_URL=postgresql://fte_user:fte_password@localhost:5432/fte_db

# Kafka
KAFKA_BOOTSTRAP_SERVERS=localhost:9092
```

---

## 📧 1. Gmail Integration

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project: "FlowSync Support"
3. Enable APIs:
   - Gmail API
   - Google Cloud Pub/Sub API

### Step 2: Create Service Account

1. Go to IAM & Admin → Service Accounts
2. Create Service Account: "flowsync-support-bot"
3. Grant roles:
   - Gmail API User
   - Pub/Sub Subscriber
4. Create JSON key and download

### Step 3: Configure Domain-Wide Delegation (G Suite only)

1. In Service Account details, click "Enable G Suite Domain-wide Delegation"
2. Copy Client ID
3. Go to admin.google.com → Security → API Controls
4. Add Client ID with scopes:
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/gmail.send`
   - `https://www.googleapis.com/auth/gmail.modify`

### Step 4: Set Up Gmail Pub/Sub (Optional - for production)

```bash
# Create Pub/Sub topic
gcloud pubsub topics create gmail-support

# Create push subscription
gcloud pubsub subscriptions create gmail-support-sub \
  --topic=gmail-support \
  --push-endpoint=https://your-domain.com/webhooks/gmail
```

### Step 5: Update .env

```env
GMAIL_API_CREDENTIALS={"type":"service_account","project_id":"your-project","private_key":"-----BEGIN PRIVATE KEY-----\nYOUR_KEY_HERE\n-----END PRIVATE KEY-----\n","client_email":"bot@your-project.iam.gserviceaccount.com"}
GMAIL_SUPPORT_EMAIL=support@yourcompany.com
```

### Step 6: Test Gmail Connection

```python
python -c "
from production.channels.gmail_handler import GmailHandler
handler = GmailHandler()
print('Gmail Handler Initialized:', handler is not None)
print('Client Available:', handler.client is not None)
"
```

---

## 💬 2. WhatsApp Integration (via Twilio)

### Step 1: Create Twilio Account

1. Sign up at [Twilio.com](https://www.twilio.com/)
2. Verify your phone number

### Step 2: Enable WhatsApp Sandbox

**For Testing (Sandbox):**
1. Go to Messaging → Try it out → Send a WhatsApp message
2. Follow instructions to join sandbox
3. Copy sandbox code

**For Production:**
1. Request WhatsApp Business API access
2. Submit business verification
3. Wait for approval (can take weeks)
4. Register phone number

### Step 3: Configure Webhook

1. Go to Messaging → Settings → WhatsApp Sandbox Settings
2. Set "When a message comes in" webhook:
   ```
   https://your-domain.com/webhooks/whatsapp
   ```

**For local testing, use ngrok:**
```bash
# Install ngrok
npm install -g ngrok

# Expose local server
ngrok http 8000

# Copy the https URL and use it in Twilio console
```

### Step 4: Update .env

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_NUMBER=+14155238886  # Sandbox number
```

### Step 5: Test WhatsApp Connection

```python
python -c "
from production.channels.whatsapp_handler import WhatsAppHandler
handler = WhatsAppHandler()
print('WhatsApp Handler Initialized:', handler is not None)
print('Twilio Configured:', bool(handler.account_sid and handler.auth_token))
"
```

---

## 🌐 3. Web Form Integration

### Step 1: Embed Form on Your Website

Copy this HTML to your website:

```html
<form id="flowsync-support" action="https://your-api.com/webhooks/web_form" method="POST">
  <input type="text" name="name" placeholder="Your Name" required>
  <input type="email" name="email" placeholder="Email" required>
  <input type="text" name="subject" placeholder="Subject" required>
  <textarea name="message" placeholder="How can we help?" required></textarea>
  <button type="submit">Get Help</button>
</form>

<script>
document.getElementById('flowsync-support').onsubmit = async (e) => {
  e.preventDefault();
  const formData = new FormData(e.target);
  const response = await fetch('/webhooks/web_form', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(Object.fromEntries(formData))
  });
  const result = await response.json();
  alert('Ticket: ' + result.ticket_id);
};
</script>
```

### Step 2: CORS Configuration

Update `production/api/main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-website.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 🧪 4. Testing with Real Accounts

### Test Gmail

1. Send email to your support email
2. Check if webhook receives it
3. Verify AI response is sent

```bash
# Send test email (if using Gmail API)
python -c "
from production.channels.gmail_handler import create_mock_gmail_webhook, GmailHandler
import asyncio

async def test():
    handler = GmailHandler()
    webhook = create_mock_gmail_webhook(
        from_email='test@example.com',
        subject='Real Gmail Test',
        body='Testing real Gmail integration'
    )
    result = await handler.process_webhook(webhook)
    print('Processed:', result)

asyncio.run(test())
"
```

### Test WhatsApp

1. Send WhatsApp message to your Twilio number
2. Check Twilio console for webhook delivery
3. Verify AI response arrives

### Test Web Form

1. Submit form on your website
2. Check API logs for submission
3. Verify ticket created

---

## 🔒 5. Security Best Practices

### Use Environment Variables

Never commit `.env` to git:

```bash
# Add to .gitignore
.env
*.key
*.pem
credentials.json
```

### Rotate Credentials Regularly

```bash
# Generate secure random strings for secrets
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### Use Secrets Manager (Production)

For production, use:
- AWS Secrets Manager
- Google Secret Manager
- Azure Key Vault
- HashiCorp Vault

---

## 📊 6. Monitoring Real Integrations

### Check Connection Status

```python
python -c "
import httpx

# Health check
r = httpx.get('http://localhost:8000/health')
print('API Health:', r.json())

# Metrics
r = httpx.get('http://localhost:8000/metrics')
print('Metrics:', r.json())
"
```

### View Logs

```bash
# API logs
docker-compose logs -f fte-api

# PostgreSQL logs
docker-compose logs -f postgres

# Kafka logs
docker-compose logs -f kafka
```

---

## 🚀 7. Production Deployment

### Update for Production

1. **Use paid Gemini API tier** (remove quota limits)
2. **Configure SSL/TLS** for webhooks
3. **Set up proper domain** (not ngrok)
4. **Enable monitoring** (Prometheus, Grafana)
5. **Configure alerts** (PagerDuty, Slack)

### Environment Variables for Production

```env
ENVIRONMENT=production
LOG_LEVEL=INFO
GEMINI_API_KEY=prod_key_here
DATABASE_URL=postgresql://user:pass@prod-db:5432/flowsync
KAFKA_BOOTSTRAP_SERVERS=prod-kafka:9092
```

---

## 🆘 Troubleshooting

### Gmail "Invalid Credentials"
- Check service account has correct scopes
- Verify domain-wide delegation is enabled
- Ensure JSON key is valid

### WhatsApp Webhook Not Receiving
- Check ngrok is running
- Verify webhook URL in Twilio console
- Check Twilio error logs

### Database Connection Failed
- Ensure PostgreSQL container is running
- Check DATABASE_URL format
- Verify credentials in .env

---

## 📞 Getting Help

### Twilio Support
- Documentation: https://www.twilio.com/docs/whatsapp
- Support: https://support.twilio.com/

### Google Cloud Support
- Documentation: https://cloud.google.com/gmail/docs
- Support: https://cloud.google.com/support

### FlowSync Issues
- Check logs: `docker-compose logs -f`
- Review API docs: http://localhost:8000/docs

---

*For more details, see docs/DEMO_SCRIPT.md and QUICKSTART.md*
