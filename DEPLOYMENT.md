# 🚀 Deployment Guide

## Quick Deploy Options

### Option 1: Railway (Easiest - Recommended)

1. **Create Account**
   - Go to [railway.app](https://railway.app/)
   - Sign up with GitHub

2. **Deploy from GitHub**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Connect your repository

3. **Add Environment Variables**
   - Go to Variables tab
   - Add all variables from `.env` file
   - Important: Add `GEMINI_API_KEY`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, etc.

4. **Configure Build**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

5. **Deploy**
   - Click "Deploy"
   - Wait for build to complete
   - Your app will be live!

---

### Option 2: Render

1. **Create Account**
   - Go to [render.com](https://render.com/)
   - Sign up with GitHub

2. **Create Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository

3. **Configure**
   - **Name**: flowsync-fte
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

4. **Add Environment Variables**
   - Click "Environment" tab
   - Add all variables from `.env`

5. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment

---

### Option 3: Heroku

1. **Install Heroku CLI**
   ```bash
   # Windows
   # Download from https://devcenter.heroku.com/articles/heroku-cli
   
   # Mac
   brew tap heroku/brew && brew install heroku
   
   # Linux
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. **Login to Heroku**
   ```bash
   heroku login
   ```

3. **Create Heroku App**
   ```bash
   cd customer-success-fte
   heroku login
   heroku create flowsync-fte
   ```

4. **Add Buildpack**
   ```bash
   heroku buildpacks:set heroku/python
   ```

5. **Set Environment Variables**
   ```bash
   heroku config:set GEMINI_API_KEY=your_key_here
   heroku config:set TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx
   heroku config:set TWILIO_AUTH_TOKEN=your_token
   heroku config:set TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
   heroku config:set MY_WHATSAPP_NUMBER=+923XXXXXXXXX
   # Add all other env vars
   ```

6. **Create Procfile**
   ```bash
   echo "web: uvicorn api.main:app --host 0.0.0.0 --port \$PORT" > Procfile
   ```

7. **Deploy**
   ```bash
   git add .
   git commit -m "Prepare for Heroku deployment"
   git push heroku main
   ```

8. **Open App**
   ```bash
   heroku open
   ```

---

### Option 4: VPS (DigitalOcean, AWS, etc.)

1. **Create VPS Instance**
   - DigitalOcean Droplet (Ubuntu 22.04)
   - AWS EC2 Instance
   - Or any VPS provider

2. **Connect to Server**
   ```bash
   ssh root@your-server-ip
   ```

3. **Install Dependencies**
   ```bash
   apt update
   apt install python3-pip python3-venv nginx -y
   ```

4. **Clone Repository**
   ```bash
   git clone https://github.com/your-username/customer-success-fte.git
   cd customer-success-fte
   ```

5. **Setup Virtual Environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

6. **Configure Environment**
   ```bash
   cp .env.example .env
   nano .env  # Edit with your credentials
   ```

7. **Setup Gunicorn**
   ```bash
   pip install gunicorn
   ```

8. **Create Systemd Service**
   ```bash
   nano /etc/systemd/system/flowsync.service
   ```
   
   Add:
   ```ini
   [Unit]
   Description=FlowSync FTE
   After=network.target

   [Service]
   User=root
   Group=www-data
   WorkingDirectory=/root/customer-success-fte
   ExecStart=/root/customer-success-fte/venv/bin/gunicorn api.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

   [Install]
   WantedBy=multi-user.target
   ```

9. **Start Service**
   ```bash
   systemctl enable flowsync
   systemctl start flowsync
   systemctl status flowsync
   ```

10. **Setup Nginx**
    ```bash
    nano /etc/nginx/sites-available/flowsync
    ```
    
    Add:
    ```nginx
    server {
        listen 80;
        server_name your-domain.com;

        location / {
            proxy_pass http://127.0.0.1:8000;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
        }
    }
    ```
    
    Enable:
    ```bash
    ln -s /etc/nginx/sites-available/flowsync /etc/nginx/sites-enabled/
    nginx -t
    systemctl restart nginx
    ```

---

## Post-Deployment Checklist

### 1. Test API Endpoints

```bash
# Health check
curl https://your-app.com/health

# Test AI
curl -X POST https://your-app.com/api/process-message \
  -H "Content-Type: application/json" \
  -d '{"channel":"webform","customer_email":"test@example.com","customer_name":"Test","subject":"Hi","message":"Hello"}'
```

### 2. Update Website URLs

Edit these files to use production URL:
- `index-robotic.html`
- `dashboard-elegant.html`
- `start-dashboard.bat`

Change `http://localhost:8001` to `https://your-app.com`

### 3. Configure Webhooks

**For WhatsApp:**
1. Go to Twilio Console
2. Navigate to WhatsApp Sandbox
3. Set webhook URL to: `https://your-app.com/webhooks/whatsapp`

**For Gmail:**
1. Go to Google Cloud Console
2. Set up Pub/Sub notifications
3. Point to: `https://your-app.com/webhooks/gmail`

### 4. Enable HTTPS

Most platforms (Railway, Render, Heroku) provide HTTPS automatically.

For VPS:
```bash
apt install certbot python3-certbot-nginx
certbot --nginx -d your-domain.com
```

### 5. Monitor Logs

**Railway/Render:** Built-in logging dashboard

**Heroku:**
```bash
heroku logs --tail
```

**VPS:**
```bash
journalctl -u flowsync -f
```

---

## Environment Variables Reference

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | ✅ | Google AI API key |
| `TWILIO_ACCOUNT_SID` | ✅ | Twilio Account SID |
| `TWILIO_AUTH_TOKEN` | ✅ | Twilio Auth Token |
| `TWILIO_WHATSAPP_NUMBER` | ✅ | WhatsApp number |
| `MY_WHATSAPP_NUMBER` | ✅ | Your test number |
| `GMAIL_CREDENTIALS` | ✅ | Gmail API key |
| `GMAIL_CLIENT_ID` | ✅ | Gmail OAuth ID |
| `GMAIL_CLIENT_SECRET` | ✅ | Gmail OAuth Secret |
| `GMAIL_ADDRESS` | ✅ | Your Gmail address |
| `ENVIRONMENT` | ⚠️ | production/development |
| `LOG_LEVEL` | ⚠️ | INFO/DEBUG/ERROR |

---

## Troubleshooting

### Build Fails

**Missing dependencies:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Runtime Errors

**Port binding:**
- Railway/Render: Use `$PORT` environment variable
- Heroku: Use `$PORT` environment variable
- VPS: Use port 8000 or configure nginx

**Environment variables not loading:**
- Check variable names match exactly
- Restart deployment after adding variables
- Check for typos in `.env`

### WhatsApp Not Working

1. Verify Account SID starts with `AC`
2. Check phone number format: `+923XXXXXXXXX`
3. Ensure WhatsApp sandbox is enabled in Twilio

### Gmail Not Working

1. Re-run authentication: `python gmail_auth_simple.py`
2. Check `credentials.json` exists
3. Verify Gmail API is enabled in Google Cloud

---

## Support

For deployment issues:
- Railway: [railway.app/help](https://railway.app/help)
- Render: [render.com/docs](https://render.com/docs)
- Heroku: [devcenter.heroku.com](https://devcenter.heroku.com/)

---

**Good luck with your deployment! 🚀**
