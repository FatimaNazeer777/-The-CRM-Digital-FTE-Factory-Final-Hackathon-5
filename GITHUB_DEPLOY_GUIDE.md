# 🚀 GitHub & Deployment Quick Start

## Part 1: Push to GitHub

### Option A: Using the Script (Easiest)

1. **Run the Script**
   ```bash
   push-to-github.bat
   ```

2. **Enter Your GitHub Username**
   - The script will prompt you
   - Type your GitHub username and press Enter

3. **Create Repository on GitHub**
   - Go to: https://github.com/new
   - Repository name: `customer-success-fte`
   - Description: "AI-Powered Customer Success FTE"
   - Choose Public or Private
   - **DO NOT** initialize with README (we already have one)
   - Click "Create repository"

4. **Complete the Push**
   - The script will push your code automatically
   - Wait for the success message

---

### Option B: Manual Steps

1. **Create Repository on GitHub**
   ```
   Go to: https://github.com/new
   Repository name: customer-success-fte
   Description: AI-Powered Customer Success FTE
   Public or Private (your choice)
   DO NOT initialize with README
   Click "Create repository"
   ```

2. **Add Remote and Push**
   ```bash
   # Replace YOUR_USERNAME with your GitHub username
   git remote add origin https://github.com/YOUR_USERNAME/customer-success-fte.git
   
   # Push to GitHub
   git push -u origin master
   ```

3. **Authenticate**
   - Use your GitHub username
   - Use Personal Access Token (NOT password)
   - Create token at: https://github.com/settings/tokens
   - Token needs `repo` scope

---

## Part 2: Deploy to Railway (Recommended)

### Step 1: Create Railway Account

1. Go to [railway.app](https://railway.app/)
2. Click "Login" → "Sign in with GitHub"
3. Authorize Railway

### Step 2: Deploy from GitHub

1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Find and select `customer-success-fte`
4. Click "Deploy Now"

### Step 3: Add Environment Variables

In Railway dashboard, go to Variables tab and add:

```env
# AI
GEMINI_API_KEY=your_gemini_key_here

# Gmail
GMAIL_CREDENTIALS=your_gmail_api_key
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_secret
GMAIL_ADDRESS=your_email@gmail.com

# Twilio/WhatsApp
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
MY_WHATSAPP_NUMBER=+923XXXXXXXXX

# App
ENVIRONMENT=production
LOG_LEVEL=INFO
```

### Step 4: Configure Build

In Railway dashboard:

1. Go to Settings tab
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

### Step 5: Deploy

1. Go to Deployments tab
2. Click "Deploy"
3. Wait for build (2-5 minutes)
4. Your app is live! 🎉

### Step 6: Get Your URL

1. Go to Settings tab
2. Copy the "Public URL"
3. Share it with the world!

---

## Part 3: Deploy to Render (Alternative)

### Step 1: Create Render Account

1. Go to [render.com](https://render.com/)
2. Sign up with GitHub

### Step 2: Create Web Service

1. Click "New +" → "Web Service"
2. Connect your GitHub repository
3. Select `customer-success-fte`

### Step 3: Configure

```
Name: flowsync-fte
Region: Choose closest to you
Branch: main
Root Directory: (leave blank)
Runtime: Python 3
Build Command: pip install -r requirements.txt
Start Command: uvicorn api.main:app --host 0.0.0.0 --port $PORT
```

### Step 4: Add Environment Variables

Click "Environment" → "Add Environment Variable"

Add all variables from `.env.example` with your actual values.

### Step 5: Deploy

Click "Create Web Service" and wait for deployment.

---

## Part 4: Deploy to Heroku

### Step 1: Install Heroku CLI

**Windows:**
- Download from: https://devcenter.heroku.com/articles/heroku-cli
- Run installer

**Mac:**
```bash
brew tap heroku/brew && brew install heroku
```

**Linux:**
```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

### Step 2: Login

```bash
heroku login
```

### Step 3: Create App

```bash
cd customer-success-fte
heroku login
heroku create flowsync-fte
```

### Step 4: Set Buildpack

```bash
heroku buildpacks:set heroku/python
```

### Step 5: Create Procfile

```bash
echo "web: uvicorn api.main:app --host 0.0.0.0 --port \$PORT" > Procfile
```

### Step 6: Add Environment Variables

```bash
heroku config:set GEMINI_API_KEY=your_key_here
heroku config:set TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxx
heroku config:set TWILIO_AUTH_TOKEN=your_token
heroku config:set TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
heroku config:set MY_WHATSAPP_NUMBER=+923XXXXXXXXX
# Add all other env vars
```

### Step 7: Deploy

```bash
git push heroku main
```

### Step 8: Open App

```bash
heroku open
```

---

## Part 5: Update Website URLs After Deployment

After deployment, update these files with your production URL:

### 1. Update index-robotic.html

Find and replace:
```javascript
http://localhost:8001 → https://your-app.railway.app
```

### 2. Update dashboard-elegant.html

Find and replace:
```javascript
http://localhost:8001 → https://your-app.railway.app
```

### 3. Commit and Push Changes

```bash
git add .
git commit -m "🚀 Update URLs for production"
git push origin master
```

Railway/Render will auto-deploy!

---

## Part 6: Configure Webhooks

### WhatsApp Webhook (Twilio)

1. Go to [Twilio Console](https://console.twilio.com/)
2. Navigate to Messaging → Try it out → WhatsApp Sandbox
3. Set "When a message comes in" to:
   ```
   https://your-app.railway.app/webhooks/whatsapp
   ```
4. Save

### Gmail Webhook (Optional)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to APIs & Services → Credentials
3. Create Pub/Sub notification
4. Point to your production URL

---

## Troubleshooting

### Push to GitHub Fails

**Error: Authentication failed**
```bash
# Create Personal Access Token
Go to: https://github.com/settings/tokens
Create token with 'repo' scope
Use token as password when pushing
```

**Error: Repository not found**
```bash
# Make sure you created the repository on GitHub
# Check the remote URL:
git remote -v

# Update if needed:
git remote set-url origin https://github.com/YOUR_USERNAME/customer-success-fte.git
```

### Deployment Fails

**Build fails:**
```bash
# Check requirements.txt is in root directory
# Verify all dependencies are listed
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Update requirements"
git push
```

**App won't start:**
```bash
# Check Start Command is correct:
uvicorn api.main:app --host 0.0.0.0 --port $PORT

# Check logs for errors:
# Railway: View logs in dashboard
# Render: View logs in dashboard
# Heroku: heroku logs --tail
```

### Environment Variables Not Working

**Check variable names:**
- Must match exactly (case-sensitive)
- No spaces around `=`
- No quotes unless needed

**Restart deployment:**
- Railway: Redeploy from Deployments tab
- Render: Manual Deploy
- Heroku: `heroku restart`

---

## Success Checklist

- [ ] Code pushed to GitHub
- [ ] Repository visible on GitHub
- [ ] Deployed to Railway/Render/Heroku
- [ ] All environment variables added
- [ ] App is accessible via public URL
- [ ] Health endpoint works: `https://your-app.com/health`
- [ ] AI endpoint works: `https://your-app.com/api/process-message`
- [ ] Website loads: `https://your-app.com/index-robotic.html`
- [ ] Dashboard accessible: `https://your-app.com/dashboard-elegant.html`
- [ ] WhatsApp webhook configured
- [ ] Gmail integration working

---

## Your Production URLs

After deployment, your URLs will be:

```
Main Website:    https://your-app.railway.app/index-robotic.html
Dashboard:       https://your-app.railway.app/dashboard-elegant.html
API Base:        https://your-app.railway.app
API Docs:        https://your-app.railway.app/docs
Health Check:    https://your-app.railway.app/health
```

---

## Need Help?

**Railway Support:**
- Docs: https://docs.railway.app
- Discord: https://discord.gg/railway

**Render Support:**
- Docs: https://render.com/docs
- Support: support@render.com

**Heroku Support:**
- Docs: https://devcenter.heroku.com/
- Support: https://help.heroku.com

---

**🎉 Congratulations! Your FlowSync FTE is now live!**

Built with ❤️ by Fatima Nazeer
