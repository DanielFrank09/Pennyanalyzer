# Deploy to Render.com (FREE 24/7 Hosting)

## Why Render?
- ✅ FREE forever
- ✅ Runs 24/7 (doesn't sleep for background workers)
- ✅ Auto-restarts if crashes
- ✅ Easy setup
- ✅ No credit card required

---

## Step 1: Prepare Your Code

### Create `requirements.txt`
```bash
cd "C:\Users\danie\Penny stock analyzer"
pip freeze > requirements.txt
```

Or manually create with:
```
python-telegram-bot==20.7
yfinance==0.2.28
pandas==2.0.3
numpy==1.24.3
requests==2.31.0
python-dotenv==1.0.0
beautifulsoup4==4.12.2
timesfm==1.0.0
ta==0.11.0
openai==1.3.0
```

### Create `render.yaml` (optional but recommended)
```yaml
services:
  - type: worker
    name: penny-stock-bot
    env: python
    buildCommand: "pip install -r requirements.txt"
    startCommand: "python telegram_bot.py"
    envVars:
      - key: OPENAI_API_KEY
        sync: false
      - key: TELEGRAM_BOT_TOKEN
        sync: false
      - key: TELEGRAM_CHAT_IDS
        sync: false
```

---

## Step 2: Push to GitHub

### If not already on GitHub:
```bash
cd "C:\Users\danie\Penny stock analyzer"

# Initialize git
git init
git add .
git commit -m "Initial commit - Penny Stock Analyzer"

# Create repo on github.com, then:
git remote add origin https://github.com/YOUR_USERNAME/penny-stock-analyzer.git
git branch -M main
git push -u origin main
```

### Create `.gitignore` first:
```
.env
*.pyc
__pycache__/
dynamic_stocks_cache.json
stock_analysis_results.csv
*.log
```

---

## Step 3: Deploy on Render

### 1. Create Account
- Go to https://render.com
- Sign up (free, no credit card)
- Connect your GitHub account

### 2. Create New Service
- Click "New +" → "Background Worker"
- Select your GitHub repo
- Name: `penny-stock-bot`
- Environment: Python 3
- Build Command: `pip install -r requirements.txt`
- Start Command: `python telegram_bot.py`

### 3. Add Environment Variables
Click "Environment" tab and add:

```
OPENAI_API_KEY = your_openai_key_here
TELEGRAM_BOT_TOKEN = your_telegram_token_here
TELEGRAM_CHAT_IDS = your_chat_id_here
```

### 4. Deploy
- Click "Create Background Worker"
- Wait 2-5 minutes for build
- Bot starts automatically!

---

## Step 4: Verify It's Running

### Check Render Logs:
```
Go to Render dashboard → Your service → Logs tab
Should see:
"Telegram Stock Bot is running!"
"Real-time scanner started"
```

### Test Telegram:
```
/start
/scanstatus
/bestpick
```

If working, you're done! 🎉

---

## Managing Your Bot

### View Logs:
- Dashboard → Your service → Logs

### Restart:
- Dashboard → Your service → Manual Deploy → Deploy latest commit

### Stop:
- Dashboard → Your service → Suspend

### Update Code:
```bash
# On your laptop
git add .
git commit -m "Update bot"
git push

# Render auto-deploys!
```

---

## Troubleshooting

### Bot not starting?
**Check:** Environment variables set correctly
**Fix:** Dashboard → Environment → Verify all keys present

### "Module not found" error?
**Check:** requirements.txt includes all packages
**Fix:** Add missing package to requirements.txt and redeploy

### Bot crashes after 1 hour?
**Check:** Render logs for error
**Fix:** Usually API rate limit or network issue - add error handling

### TimesFM not working?
**Check:** Render has enough memory
**Fix:** TimesFM might need upgrade to paid plan ($7/month for more RAM)

---

## Cost

**Free Plan:**
- 750 hours/month (enough for 24/7)
- 512 MB RAM
- Shared CPU
- Perfect for your bot!

**If you need more:**
- $7/month for 1 GB RAM (if TimesFM needs more memory)

---

## Alternative: Keep Laptop On

If Render doesn't work, you can also:

### Option A: Keep Laptop Running
```bash
# Prevent sleep on Windows
powercfg /change standby-timeout-ac 0
powercfg /change monitor-timeout-ac 0

# Run bot
python telegram_bot.py
```

### Option B: Use Task Scheduler (Windows)
1. Open Task Scheduler
2. Create Basic Task
3. Trigger: At startup
4. Action: Start program
5. Program: `C:\Path\To\Python\python.exe`
6. Arguments: `telegram_bot.py`
7. Start in: `C:\Users\danie\Penny stock analyzer`

---

## Summary

✅ **Best option:** Render.com (free, 24/7, easy)
✅ Push to GitHub
✅ Deploy on Render
✅ Bot runs forever

**Total time:** 15-20 minutes
**Cost:** $0/month

Your bot will run 24/7 even with laptop off! 🚀
